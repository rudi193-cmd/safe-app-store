# Student volunteers: for the volunteer and a parent

Students from the local schools do the interviewing. They are people with
rights in the record too: their name is theirs to give, and for a minor a
parent's or guardian's.

## Before their first interview

- **A parent's or guardian's form** for any volunteer under 18 (below),
  kept by the society. If the project runs through a school, use the
  school's own permission process as well; the school's rules (and, for
  records the school itself keeps, FERPA) may ask for more.
- **Training**, an hour is enough: read the privacy notice aloud; ask, don't
  correct (a narrator corrected mid-story stops talking); never record
  without the narrator's yes on tape; stop when they want to stop; what to
  do if a narrator says something that worries you about their safety
  ([the society's contact person]).
- **Two together, or with an adult nearby.** A student is never alone in a
  private home with an adult they don't know. The narrator's safety and
  the student's both depend on it.

## Credit

The software names the interviewer on an export only on their credit grant
(the desk's `taker_credit`); without it the record says *a volunteer
interviewer*. For a volunteer under 18 the grant is the parent's or
guardian's (`--minor`), and it ends the day they come of age
(`--of-age`): from then their name appears only on their own word, asked
anew. The GDPR's age for a child's own consent online is 16, lower in some
countries (13 at the least); a society outside the EU can simply use the
age of majority where it is (18 in most states, 19 in Nebraska).

---

**Volunteer permission: [society name] oral history project**

Volunteer: ______________________  Date of birth: __________  School: ______________

Parent or guardian: ______________________  Contact: ______________

1. [ ] My child may interview elders for the society, after its training,
   always with another volunteer or an adult present.
2. Credit: [ ] My child's name may appear with the interviews they took.
   [ ] Name them only as "a volunteer interviewer".
3. I can change either answer at any time by telling [contact]. When my
   child comes of age, the society asks them, not me.

Signed (parent or guardian): ______________________  Date: __________

**For the keeper.** If 2 says their name may appear, record it:
`python app.py consent grant-credit --taker ID --minor --by "parent: NAME" --of-age DATE`,
the DATE their birthday in the year they come of age. Put that day in the
society's calendar: on it, ask the volunteer themselves.
