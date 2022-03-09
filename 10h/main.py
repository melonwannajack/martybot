import deezer

if __name__ == '__main__':

    client = deezer.Client()
    t = client.get_radios_top()
    print(t)

