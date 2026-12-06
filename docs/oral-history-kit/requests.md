# When someone asks: see, correct, remove

Answer within a month (the GDPR's Art. 12(3); two more months if it's
complex, saying why). Check that it is the person, or someone with the
right to act for them, before answering. Keep a note of each request and
what was done.

## "What do you have about me?"

    python $WILLOW/adapters/stdlib/consent-register/consent_register.py about \
        --box BOX --person "NAME"

It lists their grants and where each stands, grants they gave for someone
else, their death or listings if any, and each story they told or that
names them, shown or held, and why. From the Intake Desk, the narrator's
disclosure chain says every time their words left. Give them a copy of
what it shows, with the stories themselves if they ask.

## "That's wrong."

At the desk: `python app.py correct --claim ID --by NARRATOR --text "..."`.
What they said stays as they said it; the correction stands beside it in
every export. Someone else saying it's wrong is not a correction: that goes
on the docket as evidence.

## "Stop showing it."

A `none` grant, sealed (`consent_register.py grant ... --may none`), and at
the desk `withhold`. Every reader's box lets it out no more at its next
refresh. Copies already handed out (a printed page, a backup) can't be
called back: say so.

## "Remove me."

    python $WILLOW/adapters/stdlib/consent-register/consent_register.py forget \
        --box BOX --person "NAME"

It lists every register file that holds their name: theirs, to delete, and
others' that mention them in passing, to remake without the name first.
Then delete the files. Then their stories: edit or remove the recordings
and transcripts that are theirs, and the parts of others' that are about
them. The box's own record keeps only hashes, which can't be matched to a
name once those files are gone. An archive may keep what it must for the
public interest (Art. 17(3)(d)); if the society relies on that, say what
and why in the answer.

## "My mother died. What happens to her story?"

The GDPR stops at death; some countries let heirs act for the dead. Record
the death (`consent_register.py died`, sealed): a story she gave `--after
death` is now let out, and stories naming her no longer wait on her say.
What she said no to stays no.
