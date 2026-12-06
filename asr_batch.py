# Copyright (C) 2026 noxist
#
# This program is free software: you can redistribute it and/or modify
# it under the terms of the GNU General Public License as published by
# the Free Software Foundation, either version 3 of the License, or
# (at your option) any later version.
#
# This program is distributed in the hope that it will be useful,
# but WITHOUT ANY WARRANTY; without even the implied warranty of
# MERCHANTABILITY or FITNESS FOR A PARTICULAR PURPOSE.  See the
# GNU General Public License for more details.
#
# You should have received a copy of the GNU General Public License
# along with this program.  If not, see <https://www.gnu.org/licenses/>.
#
# Written entirely by an AI (neural network); tested and verified to work.

import argparse

from asr_core import LANGUAGE, MODEL, transcribe_folder


def main():
    parser = argparse.ArgumentParser(description="Transcribe audio files in a folder.")
    parser.add_argument("src_dir")
    parser.add_argument("out_dir")
    parser.add_argument("-l", "--language", default=LANGUAGE)
    parser.add_argument("-m", "--model", default=MODEL)
    args = parser.parse_args()
    print(transcribe_folder(args.src_dir, args.out_dir, args.language, args.model))


if __name__ == "__main__":
    main()
