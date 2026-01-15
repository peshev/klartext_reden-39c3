# 
import argparse
import re

import requests
import telnetlib3

from utils import telnet_auth


def get_title_by_isbn(isbn):
    books_response = requests.get("https://www.googleapis.com/books/v1/volumes", params={"q": f"isbn:{isbn}"}).json()
    if 'items' not in books_response:
        print(books_response)
        raise ValueError()
    return books_response['items'][0]['volumeInfo']['title']

token_regex = re.compile("To make the cat wave present it with the following token: (0x[A-Z0-9]+)")
def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("-H", "--host",
                        help="The host for the tunnelled telnet server to connect to",
                        required=False, default="localhost")
    parser.add_argument("-P", "--port",
                        help="The port for the tunnelled telnet server to connect to",
                        type=int)
    parser.add_argument("-u", "--username",
                        help="The username for telnet login", )
    parser.add_argument("-p", "--password",
                        help="The password for telnet login", )
    args = parser.parse_args()

    with telnetlib3.Telnet(args.host, args.port) as t:
        if telnet_auth(t, args.username, args.password, b"Enter title for ISBN"):
            isbn = t.read_until(b"?").lstrip().rstrip(b"?").decode("ascii")
            t.write(get_title_by_isbn(isbn).encode("utf-8") + b"\n")
            print(token_regex.search(t.read_all().decode()).group(1))


if __name__ == '__main__':
    main()
