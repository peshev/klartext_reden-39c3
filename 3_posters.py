import argparse
import datetime
import itertools
import sys
from math import factorial

posters = [
    # #2
    "should the fifth letter of your username be a, b, c,"
    " d, e, f or g, your password will contain s. check t"
    "he sixth spot in your username, if it's within the h"
    " to m range, add g to your password. usernames with "
    "n to s as their second_to_last character necessitate"
    " n in the password. when your username concludes wit"
    "h t through z, this results in w being added to your password.",

    # WINKEKATZEN CHALLENGE - #3
    "when the username starts with a letter from h to m,"
    " u appears in your password. when your usernames se"
    "cond position letter ranges from n to s, #5 is pres"
    "ent in your password. when the third character of y"
    "our username is t through z, y will be in your pass"
    "word. for usernames where the fourth letter is a, 2"
    ", c, d, 5, f or i, the password contains e.",

    # PINK - #9
    "for usernames starting with letters t through z, the password "
    "includes #7. if your username begins with a letter between n a"
    "nd s, your password contains j. when the username starts with "
    "a letter from h to m, u appears in your password. if the first"
    " letter of the username is in a to g, then z is in your passwo"
    "rd.",

    # HOT-WIRE (Rocket) - #10
    "if the second letter of the username is in a to g, then #9 is i"
    "n your password. when the second character of your username is"
    " t through z, a will be in your password. for usernames with a"
    " second letter in the h to m range, the password includes d. w"
    "hen your usernames second position letter ranges from n to s, "
    "e is present in your password.",

    # Winkekatzen Challenge - #13
    "check the fifth letter: if it's within the t_z range, r"
    "emember to include #4 in your password. your password re"
    "quires the letter r when position #5 of your username co"
    "ntains h to m. should the fifth letter of your username"
    " be a, b, c, d, e, f or g, your password will contain s"
    ". k becomes a mandatory character in your password if y"
    "our username's #5 position is n through s.",

    # HOT-WIRE - #14
    "for usernames where character no. #6 is n_s, the password will i"
    "nclude the letter h. your password must contain z if the antepen"
    "ultimate letter of your username is between t and z. should your"
    " username's #6 th position hold any letter from a through g, l b"
    "ecomes part of your password. check the sixth spot in your usern"
    "ame, if it's within the h to m range, add g to your password.",

    # Winkekatzen Challenge - #16
    "an ending letter of h_m in your username ensures t"
    "hat p appears in your password. the ultimate posit"
    "ion holding n_s prompts the inclusion of x in your"
    " password. b is warranted in your password if the "
    "closing character of your username spans from a to"
    " g. when your username concludes with t through z,"
    " this results in w being added to your password.",

    # ARDUINO-SPATI
    "if the first letter of the username is in a to g, then z is in "
    "your password. for usernames with a second letter in the h to m"
    " range, the password includes d. if your username's third lette"
    "r fails between n and s, your password contains v. when the fou"
    "rth character of your username is t through z, #8 will be in yo"
    "ur password.",

    # WINKEKATZEN CHALLENGE (white)
    "your password requires the letter r when position #"
    "5 of your username contains h to m. for usernames w"
    "here character no. #6 is n_s, the password will inc"
    "lude the letter h. in case your username's #7th let"
    "ter is between t and z, #1 will be incorporated int"
    "o your password. b is warranted in your password if"
    " the closing character of your username spans from "
    "a to g.",
]


def between(_from, to):
    def _between(c):
        assert len(c) == 1 and len(_from) == 1 and len(to) == 1
        return ord(_from) <= ord(c) <= ord(to)

    return _between


def is_in(lst):
    def _is_in(c):
        return c in lst

    return _is_in


charset_rules = [
    ('if the first letter of the username is in a to g, then z is in your password',
     1, between("a", "g"), "z"),

    ('when the username starts with a letter from h to m, u appears in your password',
     1, between("h", "m"), "u"),

    ("if your username begins with a letter between n and s, your password contains j",
     1, between("n", "s"), "j"),

    ("for usernames starting with letters t through z, the password includes #7",
     1, between("t", "z"), "7"),

    ("if the second letter of the username is in a to g, then #9 is in your password",
     2, between("a", "g"), "9"),

    ('for usernames with a second letter in the h to m range, the password includes d',
     2, between("h", "m"), "d"),

    # ("when your usernames second position letter ranges from n to s, e is present in your password",
    #  2, between("n", "s"), "e"), # Variant 1

    ('when your usernames second position letter ranges from n to s, #5 is present in your password',
     2, between("n", "s"), "5"),  # Variant 2

    ("when the second character of your username is t through z, a will be in your password",
     2, between("t", "z"), "a"),

    ("if your username's third letter fails between n and s, your password contains v",
     3, between("n", "s"), "v"),

    ('when the third character of your username is t through z, y will be in your password',
     3, between("t", "z"), "y"),

    ('when the fourth character of your username is t through z, #8 will be in your password',
     4, between("t", "z"), "8"),

    ('for usernames where the fourth letter is a, 2, c, d, 5, f or i, the password contains e',
     4, is_in("a2cd5fi"), "e"),

    ("should the fifth letter of your username be a, b, c, d, e, f or g, your password will contain s",
     5, is_in("abcdefg"), "s"),

    ('your password requires the letter r when position #5 of your username contains h to m',
     5, between("h", "m"), "r"),

    ("k becomes a mandatory character in your password if your username's #5 position is n through s",
     5, between('n', 's'), "k"),

    ("check the fifth letter: if it's within the t_z range, remember to include #4 in your password",
     5, between("t", "z"), "4"),

    ("should your username's #6 th position hold any letter from a through g, l becomes part of your password",
     6, between("a", "g"), "l"),

    ("check the sixth spot in your username, if it's within the h to m range, add g to your password",
     6, between("h", "m"), "g"),

    ('for usernames where character no. #6 is n_s, the password will include the letter h',
     6, between("n", "s"), "h"),

    ('your password must contain z if the antepenultimate letter of your username is between t and z',
     6, between("t", "z"), "z"),

    ("in case your username's #7th letter is between t and z, #1 will be incorporated into your password",
     7, between("t", "z"), "1"),

    ("usernames with n to s as their second_to_last character necessitate n in the password",
     7, between("n", "s"), "n"),

    ('b is warranted in your password if the closing character of your username spans from a to g',
     8, between("a", "g"), "b"),

    ("the ultimate position holding n_s prompts the inclusion of x in your password",
     8, between("n", "s"), "x"),

    ("an ending letter of h_m in your username ensures that p appears in your password",
     8, between("h", "m"), "p"),

    ("when your username concludes with t through z, this results in w being added to your password",
     8, between("t", "z"), "w"),
]


def parse_sentences():
    all_sentences = " ".join(p.strip() for p in posters)
    sentences = []
    for i in all_sentences.split("."):
        if i.startswith(" #"):
            sentences[-1] += "." + i
        elif i.strip():
            sentences.append(i.strip())
    return sentences


def get_sentences_without_rules(sentences):
    rule_sentences = set(cr[0] for cr in charset_rules)
    return [s for s in sentences if s not in rule_sentences]


def generate_charset(username):
    charset_placeholder = "*"
    charset = [charset_placeholder] * 8
    sentence_set = set()
    rules_by_letter_number = {}
    for sentence, letter_number, fn, c in charset_rules:
        if sentence in sentence_set:
            continue
        rules_by_letter_number.setdefault(letter_number, []).append((fn, c))
        sentence_set.add(sentence)
    for i, l in enumerate(username):
        rules_for_letter = rules_by_letter_number.get(i + 1)
        for fn, c in rules_for_letter:
            if fn(l):
                assert charset[i] == charset_placeholder, f"Already have a character for position {i}: {charset[i]}"
                charset[i] = c
    return "".join(charset).upper()


def write_wordlist(charset, length, prefix, filename):
    def do_write(f):
        for password in itertools.permutations(charset, length):
            f.write(prefix + "".join(password) + "\n")

    if filename == "-":
        do_write(sys.stdout)
    else:
        with open(filename, "w") as f:
            do_write(f)


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("-u", "--username",
                        help="The username to calculate password character set for",
                        required=False)
    parser.add_argument("-l", "--length",
                        help="The fixed length of the password",
                        required=False, default=8, type=int)
    parser.add_argument("--pps",
                        help="The cracking speed in passwords per second",
                        required=False, default=25, type=int)
    parser.add_argument("-p", "--prefix",
                        help="The prefix of the password",
                        required=False, default="39c3_")
    parser.add_argument("-o", "--output",
                        help="The file to output the wordlist to. (- means stdout)",
                        required=False)
    args = parser.parse_args()

    print(f"Number of posters: {len(posters)}", file=sys.stderr)
    print(f"Number of rules: {len(charset_rules)}", file=sys.stderr)

    sentences_not_in_rules = get_sentences_without_rules(parse_sentences())
    print(f"Sentences not in rules: {len(sentences_not_in_rules)}", file=sys.stderr)
    print("\n".join(sentences_not_in_rules), file=sys.stderr)

    if not args.username:
        parser.print_usage()
        parser.exit()
    if len(args.username) != 8:
        parser.exit(1, f"[ERROR] Username is {len(args.username)} characters long - it must be 8 characters long\n")
    charset = generate_charset(args.username)

    print(f"Charset: {charset} ({len(charset)})", file=sys.stderr)

    keyspace_size = factorial(args.length) / factorial(args.length - len(charset))
    print(f"Keyspace size: {keyspace_size}", file=sys.stderr)

    print(f"Time to crack at {args.pps} p/s: {datetime.timedelta(seconds=keyspace_size / args.pps)}", file=sys.stderr)

    if args.output:
        write_wordlist(charset, args.length, "39c3_", args.output)


if __name__ == '__main__':
    main()
