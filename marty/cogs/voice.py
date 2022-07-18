import asyncio
import itertools
import random
from typing import MutableSequence

import disnake
import httpx
from async_timeout import timeout
from bs4 import BeautifulSoup
from disnake.ext.commands import Context, Bot, CommandError
from disnake import FFmpegPCMAudio
from marty.cogs.ybdl import YTDLSource, FFMPEG_OPTIONS
from marty.exceptions import VoiceError, YTDLError
from marty.helpers.melogger import get_logger

logger = get_logger('voice')


class Song:
    __slots__ = ('source', 'requester')

    def __init__(self, source: YTDLSource):
        self.source = source
        self.requester = source.requester

    def create_embed(self):
        embed = (disnake.Embed(title=f'_{self.source.title}_',
                               description=self.source.description[:256],
                               color=disnake.Color.red())
                 .add_field(name='Duration', value=self.source.duration, inline=True)
                 # .add_field(name='Requested by', value=self.requester.name, inline=True)
                 .add_field(name='Uploader',
                            value=f'[{self.source.uploader}]({self.source.uploader_url})',
                            inline=True)
                 .add_field(name='URL',
                            value=f'[Jump!]({self.source.url})')

                 .add_field(name='Views', value=self.source.views, inline=True)
                 .add_field(name='Likes', value=self.source.likes, inline=True)
                 .add_field(name='Views / Likes', value=round(self.source.likes / self.source.views, 5), inline=True)

                 .set_image(url=self.source.thumbnail)
                 # .set_author(name=self.requester.name, icon_url=self.requester.avatar.url))
                 .set_footer(text=f'Requested by {self.requester.name}',
                             icon_url=self.requester.avatar.url)
                 )
        return embed


class SongQueue(asyncio.Queue):
    _queue: MutableSequence = None

    def __getitem__(self, item):
        if isinstance(item, slice):
            return list(itertools.islice(self._queue, item.start, item.stop, item.step))
        else:
            return self._queue[item]

    def __iter__(self):
        return self._queue.__iter__()

    def __len__(self):
        return self.qsize()

    def clear(self):
        self._queue.clear()

    def shuffle(self):
        random.shuffle(self._queue)

    def remove(self, index: int):
        del self._queue[index]


class VoiceState:
    def __init__(self, bot: Bot, ctx: Context):
        self.bot = bot
        self._ctx = ctx

        self.current = None
        self.voice = None
        self.next = asyncio.Event()
        self.songs = SongQueue()
        self.song_history = []
        self.exists = True

        self._loop = False
        self._autoplay = True
        self._volume = 0.5
        self.skip_votes = set()

        self.audio_player = bot.loop.create_task(self.audio_player_task())

    def __del__(self):
        self.audio_player.cancel()

    @property
    def loop(self):
        return self._loop

    @loop.setter
    def loop(self, value: bool):
        self._loop = value

    @property
    def autoplay(self):
        return self._autoplay

    @autoplay.setter
    def autoplay(self, value: bool):
        self._autoplay = value

    @property
    def volume(self):
        return self._volume

    @volume.setter
    def volume(self, value: float):
        self._volume = value

    @property
    def is_playing(self):
        return self.voice and self.current

    async def audio_player_task(self):
        while True:
            self.next.clear()
            self.now = None

            if not self.loop:
                # If autoplay is turned on wait 3 seconds for a new song.
                # If no song is found, find a new one,
                # else if autoplay is turned off try to get the
                # next song within 3 minutes.
                # If no song will be added to the queue in time,
                # the player will disconnect due to performance
                # reasons.
                if self.autoplay and self.current:
                    try:
                        async with timeout(3):
                            self.current = await self.songs.get()
                    except asyncio.TimeoutError:
                        # Spoof user agent to show whole page.
                        headers = {
                            'User-Agent': 'Mozilla/5.0 (compatible; Bingbot/2.0; +http://www.bing.com/bingbot.htm)'}
                        song_url = self.current.source.url
                        # Get the page
                        async with httpx.AsyncClient() as client:
                            response = await client.get(song_url, headers=headers)

                        soup = BeautifulSoup(response.text, features='lxml')

                        # Parse all the recommended videos out of the response and store them in a list
                        recommended_urls = []
                        for li in soup.find_all('li', class_='related-list-item'):
                            a = li.find('a')

                            # Only videos (no mixes or playlists)
                            if 'content-link' in a.attrs['class']:
                                recommended_urls.append(f'https://www.youtube.com{a.get("href")}')

                        ctx = self._ctx

                        # Chose the next song so that it wasnt played recently

                        next_song = recommended_urls[0]

                        for recommended_url in recommended_urls:
                            not_in_history = True
                            for song in self.song_history[:15]:
                                if recommended_url == song.source.url:
                                    not_in_history = False
                                    break

                            if not_in_history:
                                next_song = recommended_url
                                break

                        async with ctx.typing():
                            try:
                                source = await YTDLSource.create_source(ctx, next_song, loop=self.bot.loop)
                            except YTDLError as e:
                                await ctx.send('An error occurred while processing this request: {}'.format(str(e)))
                                self.bot.loop.create_task(self.stop())
                                self.exists = False
                                return
                            else:
                                song = Song(source)
                                self.current = song
                                await ctx.send('Autoplaying {}'.format(str(source)))

                else:
                    try:
                        async with timeout(180):  # 3 minutes
                            self.current = await self.songs.get()
                    except asyncio.TimeoutError:
                        self.bot.loop.create_task(self.stop())
                        self.exists = False
                        return

                self.song_history.insert(0, self.current)
                self.current.source.volume = self._volume
                self.voice.play(self.current.source, after=self.play_next_song)
                await self.current.source.channel.send(embed=self.current.create_embed())

            # If the song is looped
            elif self.loop:
                self.song_history.insert(0, self.current)
                self.now = FFmpegPCMAudio(self.current.source.stream_url, **FFMPEG_OPTIONS)
                self.voice.play(self.now, after=self.play_next_song)

            await self.next.wait()

    def play_next_song(self, error=None):
        if error:
            raise VoiceError(str(error))

        self.next.set()

    def skip(self):
        self.skip_votes.clear()

        if self.is_playing:
            self.voice.stop()

    async def stop(self):
        self.songs.clear()

        if self.voice:
            await self.voice.disconnect()
            self.voice = None


async def ensure_voice(context: Context):
    if context.voice_client is None:
        if context.author.voice:
            logger.info('Connecting to channel')
            await context.author.voice.channel.connect()
        else:
            await context.send("You are not connected to a voice channel.")
            raise CommandError("Author not connected to a voice channel.")
    elif context.voice_client.is_playing():
        context.voice_client.stop()
