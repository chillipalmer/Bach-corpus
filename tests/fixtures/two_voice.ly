\version "2.24.0"
% Test fixture (original, CC0): same music as two_voice.krn, absolute pitches
upper = { \key g \major \time 3/4 \partial 4 g'8 a' | b'4~ b' cis''\trill | << { d''4 e'' fis'' } \\ { a'4 b' cis'' } >> | \grace a'8 g'2.\fermata \bar "|." }
lower = { \clef bass \key g \major \time 3/4 \partial 4 r4 | g2. | d4 e fis | g2.\fermata }
\score { \new PianoStaff << \new Staff = "up" \upper \new Staff = "down" \lower >> \layout { } }
