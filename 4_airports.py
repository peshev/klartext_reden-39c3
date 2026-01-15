import argparse
import csv
import datetime
from io import StringIO

import pytz
from pytz import timezone

import requests


def get_airport_timezones():
    resp = requests.get(
        "https://gist.githubusercontent.com/mattjohnsonpint/6d219c48697c550c2476/raw/923f4cef29d2600d2474b743f6db94acc811ffce/timezones.csv")
    resp.raise_for_status()
    return {i['iata_code']: i['iana_tz'] for i in csv.DictReader(StringIO(resp.text))}


def load_airport_events(filename):
    with open(filename) as fp:
        return list(csv.DictReader(fp, delimiter=";"))


def sort_airport_events_by_utc_time(airport_events, airport_timezones):
    def airport_event_time2utc(event):
        tz = timezone(airport_timezones[event['SITE']])
        airport_local_time = datetime.datetime.strptime(event['TIME'], "%Y-%m-%d %H:%M:%S")
        airport_tz_time = tz.localize(airport_local_time, is_dst=False)
        event['TIME'] = airport_tz_time
        event['TIME_UTC'] = airport_tz_time.astimezone(pytz.UTC)
        return event

    return sorted(map(airport_event_time2utc, airport_events), key=lambda k: k['TIME'])


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("filename", help="Airport events CSV filename")
    args = parser.parse_args()
    
    for i, airport_event in enumerate(
            sort_airport_events_by_utc_time(load_airport_events(args.filename), get_airport_timezones())):
        print(i + 1, airport_event['EVENT'][0], airport_event['SITE'], airport_event['TIME_UTC'].isoformat())


if __name__ == '__main__':
    main()
