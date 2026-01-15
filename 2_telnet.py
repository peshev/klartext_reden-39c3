import base64
import hashlib
import re

import argparse
import telnetlib3
from utils import telnet_auth


def get_brailleconst(first_hotwire_time_s, catsecret):
    """
    time of your first hotwire game in ms plus catsecret
    """
    first_hotwire_time_ms = int(first_hotwire_time_s * 1000)

    return str(first_hotwire_time_ms + catsecret)


def get_password(rfid, brailleconst):
    """
     Pass: ucase(LEFT(SHA256(RFID | BRAILLECONST), 8))
           where RFID = (Byte 00-03) UID from RFID TAG e.g: 01AF0203, 
           for BRAILLECONST check in the vicinity of the cat
     Hint: | means concatenation
    """
    rfid = rfid.upper()
    assert re.match("[0-9A-F]{8}", rfid), f"Invalid 4-byte RFID UID: {rfid}"

    plaintext = rfid + brailleconst
    print(f"RFID | BRAILLECONST == {plaintext}")
    return hashlib.sha256(plaintext.encode("ascii")).hexdigest()[:8].upper()


telnet_is_insecure = b'TELNET IS INSECURE, USE THIS TO ESTABLISH A SECURE CONNECTION'


def challenge_auth(t, username, rfid, first_hotwire_time_s, catsecret):
    password = get_password(rfid, get_brailleconst(first_hotwire_time_s, catsecret))
    print(f"Username: {username}")
    print(f"Password: {password}")
    return telnet_auth(t, username, password, b"Select nickname for scoreboard (3 chars, A-Za-z0-9): ")


def stage_2(telnet_server, username, rfid, first_hotwire_time_s, catsecret, nick, output_filename):
    with telnetlib3.Telnet(telnet_server) as t:
        if challenge_auth(t, username, rfid, first_hotwire_time_s, catsecret):
            t.write(nick + b"\n")
            remainder = t.read_all()
            assert t.eof
            assert remainder.startswith(nick), f"Expected nickname, got {remainder}"
            remainder = remainder[len(nick):].lstrip()
            assert remainder.startswith(telnet_is_insecure)
            remainder = remainder[len(telnet_is_insecure):].lstrip()
            remainder = remainder.decode("ascii")
            match = re.match(r"{\s*\"pass\"\s*:\s*(/.+?/)\s*,\s*\"file\"\s*:\s*\"(.+?)\"\s*}", remainder)
            assert match, f"Unable to match {remainder}"
            pass_regex_str, file_b64 = match.groups()
            print(f"File password must match {pass_regex_str}")
            with open(output_filename, "wb") as f:
                f.write(base64.b64decode(file_b64))
            print(f"Dumped file to {output_filename}")


# nonce = "663d9f0b2fdd"
def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("-H", "--host", 
                        help="Hostname or IP address of telnet server",
                        default="telnet.tt23.it")
    parser.add_argument("-P", "--port",
                        help="Port number for the telnet server",
                        default=23, type=int)
    parser.add_argument("-u", "--username",
                        help="Username for telnet server",)
    parser.add_argument("-r", "--rfid",
                        help="RFID to use in constructing the password",)
    parser.add_argument("-f", "--first-hotwire-time",
                        help="First hotwire time in seconds to use in constructing the password",
                        type=float,)
    parser.add_argument("-c", "--catsecret",
                        help="Catsecret to use in constructing the password",
                        type=int,)
    parser.add_argument("-n", "--nickname",
                        help="Nickname for the scoreboard",)
    parser.add_argument("-o", "--output-filename",
                        help="Output filename",)
    args = parser.parse_args()
    
    # stage_2(
    #     telnet_server="telnet.tt23.it",
    #     username="krounqua",
    #     rfid="049D521D",
    #     first_hotwire_time_s=64.523 + 12.079,
    #     catsecret=23,
    #     nick=b"BBP"
    # )

    stage_2(
        telnet_server=args.host,
        username=args.username,
        rfid=args.rfid,
        first_hotwire_time_s=args.first_hotwire_time,
        catsecret=args.catsecret,
        nick=args.nickname.encode("ascii"),
        output_filename=args.output_filename,
    )
    

if __name__ == '__main__':
    main()
