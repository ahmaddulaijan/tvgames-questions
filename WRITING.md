# How the questions are written (for the AI writers and checkers)

Audience: a Saudi family in Dammam/Riyadh playing on the living-room TV: adults, and a boy (محمد) who knows
Sonic from the three live-action films only and Mario from the Switch games and the two films.
Language: clear Modern Standard Arabic with Saudi-friendly wording. Every question ends with «؟».
Numbers inside text may use Arabic-Indic digits (١٢٣) as the existing bank does.

## Hard rules (a question that breaks one is deleted, not fixed by guessing)
- **The answer must be certain.** Only well-established facts with one correct answer that every reputable source
  agrees on. Nothing that changed recently or may change (current office holders, records, prices, populations,
  "latest" anything, sports results after 2023), nothing disputed, nothing that depends on a source.
- No answer inside the question ("ما اسم الصحراء الكبرى… => الصحراء الكبرى").
- No two answers joined by «أو». No "both are right".
- No obscure trivia: no dates of minor battles, no areas in km², no founding years of clubs/companies, no
  production trivia (box office, how long a film took), no voice actors, designers or release years.
- Islamic questions: only matters agreed upon by all (no fiqh disputes); Quran facts must be exact.
- Within a pack and against every earlier pack and the built-in bank, **no repeated question and no repeated
  fact** asked in other words.
- Multiple choice (quiz): exactly 4 options, one right, three plausible but clearly wrong, no "all of the above".

## Levels
- **سهلة (easy):** a 9-year-old answers it; everyday knowledge.
- **متوسطة (medium):** ordinary adult general knowledge.
- **صعبة (hard):** a well-read adult has to think, but it is still a fair, famous fact, not trivia.
For سين جيم the points sit inside each level: 200 is the easy end of that level, 600 the hard end.

## Pack format
`packs/<game>/<level>-NNNN.json`:
{"id": "<game>-<level>-NNNN", "game": "<game>", "level": "easy|medium|hard", "items": [ ... ]}
Each item has a unique "id" = "<game>-<level>-NNNN-<index 3 digits>", e.g. "quiz-easy-0001-007".
- quiz: {"id", "cat": one of ثقافة عامة | إسلامية | السعودية | علوم وطبيعة | رياضة, "q", "a": [4], "c": 0-3}
  (vary the position of the right answer evenly)
- seenjeem: {"id", "cat", "p": 200|400|600, "q", "a"}   categories: the 13 of the built-in bank
- horof: {"id", "l": letter, "q", "a"}   the answer starts with the letter l (ignoring «ال»), one word or a short name
- A seenjeem item may also carry "img": the file name of a picture **shipped inside the app**
  (assets/img/), e.g. "mario_mario.png". The question is then «من هذه الشخصية؟» and the picture is
  what makes it unique, so the same wording may repeat as long as the picture differs. Never invent
  an img: only names that already exist in the app.
- wordle: {"id", "w", "n"}   a real, common Arabic word of exactly n letters (n = 5, 6 or 7) after folding أ إ آ -> ا;
  letters ء ؤ ئ ة ى count as letters; no diacritics, no spaces, no proper names

### The room games
These are played by the whole room rather than against a bank of right answers, so they have their
own shapes. All of them use level "medium": they have no easy/hard split. A build that does not
know one of these games simply never uses its pack, so adding to them is always safe.
- liar (من الكذاب؟): {"id", "q", "a"}
  A question nobody in the room knows, whose real answer sounds ordinary once heard — that is what
  makes an invented answer believable. One or two words. The answer must NOT appear inside the
  question, or there is nothing to lie about. Ends with «؟».
- taboo (اشرح ولا تقول): {"id", "w", "no": [2-5]}
  "w" is the thing to describe; "no" are the words the describer may not say. They must be the
  words anyone would reach for first — that is the whole game. None of them may be "w" itself.
- act (مثّلها): {"id", "w"}
  Something that can be acted out silently, usually a short action («يغسل سيارته»), not a noun.
  A nine-year-old has to be able to act it in a living room with nothing in their hands.
- order (رتّبها صح): {"id", "q", "a": [3-6 in the right order], "ends"}
  "a" is the correct sequence, and "ends" names the two ends («الأصغر ← الأكبر»). Only sequences
  nobody argues about: size, time, distance, steps of something. No «؟» needed — it is an order.
- truefalse (صح ولا غلط): {"id", "q", "t": true|false, "why"}
  A plain statement, not a question, so no «؟». "t" must be a real boolean. "why" is one short
  line shown after the answer; leave it "" when the statement needs none. Roughly half true.
- whois (مين فينا؟): {"id", "q"}
  A question about the people in the room, with no answer at all. Every one must be warm: a
  compliment or a laugh, never a dig — this is a game a family plays together.
