#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""ledger/ の各会社に、今月の窓が無ければ作る。

窓は毎月必ず開く。何も起きていない月も開く。
不定期に開くと、開いたこと自体が合図になってしまうから。
"""

import json
import pathlib
import datetime

JST = datetime.timezone(datetime.timedelta(hours=9))
LEDGER = pathlib.Path(__file__).resolve().parents[2] / "ledger"

OPEN_DAYS = 7  # 窓が開いている日数


def month_key(d):
    return "%04d-%02d" % (d.year, d.month)


def make_window(prev_window, first_day):
    """前の月の窓から、群と人数を引き継いで新しい窓を作る。"""
    closes = first_day + datetime.timedelta(days=OPEN_DAYS)
    w = {
        "opens": first_day.isoformat(),
        "closes": (closes - datetime.timedelta(seconds=1)).isoformat(),
    }
    for key in ("voters", "threshold", "thresholdNote", "group",
                "publicKey", "trustees", "note"):
        if key in prev_window:
            w[key] = prev_window[key]
    return w


def main():
    if not LEDGER.is_dir():
        print("ledger/ がありません。")
        return

    today = datetime.datetime.now(JST)
    first_day = today.replace(day=1, hour=0, minute=0, second=0, microsecond=0)
    this_month = month_key(today)

    opened = 0
    for company in sorted(p for p in LEDGER.iterdir() if p.is_dir()):
        months = sorted(p for p in company.iterdir() if p.is_dir())
        if not months:
            print("%s: 前の月がないので、最初の窓は手で作ってください。" % company.name)
            continue

        if (company / this_month).exists():
            print("%s: %s はもう開いています。" % (company.name, this_month))
            continue

        prev = months[-1]
        prev_window_file = prev / "window.json"
        if not prev_window_file.exists():
            print("%s: %s に window.json がありません。" % (company.name, prev.name))
            continue

        prev_window = json.loads(prev_window_file.read_text(encoding="utf-8"))

        target = company / this_month
        target.mkdir(parents=True)
        (target / "window.json").write_text(
            json.dumps(make_window(prev_window, first_day),
                       ensure_ascii=False, indent=2) + "\n",
            encoding="utf-8")
        (target / "ballots.jsonl").write_text("", encoding="utf-8")

        print("%s: %s をひらきました。" % (company.name, this_month))
        opened += 1

    print("ひらいた窓: %d" % opened)


if __name__ == "__main__":
    main()
