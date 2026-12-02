# NASA, rebuilt from willow pieces

Each pool is something the old site did. Each step is the willow add-on that
does it now, over the NASA box: the rallies' JSON as passages (gather, then
json-paths), the story and the code read where they are.

    python $WILLOW/adapters/stdlib/stack/stack.py --box BOXES/nasa --stack nasa-stack.md --to RUN

## the calendar: what's coming
# Want: "If you wanted to know what was happening next month, you checked the calendar."
- coming-up -- --box {box} --days 400

## a rally's history, oldest first
# Want: "Every rally photo... nearly two decades of going places together." One rally, every line, dated.
- fuzzy-dates -- --box {box}
- timeline -- --box {box} --to {box}-amerivespa.md "amerivespa"
- first-mention -- --box {box} "amerivespa"

## who was there
# Want: "If you were there, you're in here somewhere." Everyone the files name, and where.
- people -- --box {box}

## where it was
# Want: "From coasts to cornfields to everywhere scooters could get to." Every place the files name, and every line each is on.
- place-names -- --box {box} --at {box}-geo.json

## correct the record
# Want: "Fix dates, names, places that got mixed up." What says the same thing twice, and what disagrees.
- duplicates -- --box {box}
- contradictions -- --box {box}

## before it disappears
# Want: "We're copying everything before it disappears." Every file hashed, the box checked.
- fixity -- --box {box}
- box-health -- --box {box}

## what needs you
# Want: claims, stories and corrections wait for a seal; one page of what's waiting.
- digest -- --box {box}
