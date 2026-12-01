# find documentation for ezgmail module at https://pypi.org/project/EZGmail/
# Simple Simon says module that checks recent email subjects and responds to
# matching commands. Keep Gmail credentials out of version control.

import re
import time

import ezgmail


def process_recent_messages(rec_threads):
    """Handle recent threads once and report whether polling should continue."""
    keep_running = True
    sender_pattern = re.compile(r"<(.*)@(.*)>")

    for thread in rec_threads:
        subject_words = thread.messages[0].subject.split(" ")
        sender = thread.messages[0].sender
        # Protected condition: require >= 3 words so "Simon says:" with no command
        # payload does not send an empty reply or trash the thread.
        if len(subject_words) >= 3 and subject_words[:2] == ["Simon", "says:"]:
            command = subject_words[2:]
            match = sender_pattern.search(sender)
            if match is None:
                continue
            reply_address = match.group(0).strip("<>")
            reply_content = "I am now doing " + " ".join(command)
            ezgmail.send(reply_address, reply_content, reply_content)
            ezgmail._trash(thread)
        if subject_words and subject_words[0] == "ENDTASK":
            keep_running = False

    return keep_running


def main():
    """Poll Gmail once per minute until an ENDTASK message appears."""
    keep_running = True
    while keep_running:
        keep_running = process_recent_messages(ezgmail.recent())
        if keep_running:
            time.sleep(60)


if __name__ == "__main__":
    main()
