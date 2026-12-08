%...+....1....+....2....+....3....+....4....+....5....+....6....+....7....+....

\version "2.24.0"
\language "english"

\include "global-variables.ily"

%%% Positions and shapes %%%

tieShapeA = \shape #'((0.7 . -0.6) (0 . -0.75) (0 . -0.75) (0 . -0.6)) \etc
tieShapeB = \shape #'((0 . 0) (0 . 0.25) (0 . 0.25) (0 . 0)) \etc

%%% Music %%%

global = {
  \time 4/4
  \key g \major
}

rightHandUpper = \relative {
  \repeat volta 2 {
    \voiceOne b'8 a b c  d a d c |
    b8 d g4~  g8 a16 g  fs4 |
    g8 fs g a  b fs b a |
    g8 a16 b  c4~  c8 b16 a b8 b, |
    e8 fs16 g  a4~  a8 g16 fs g8 g, |
    c8 d16 e  f4~  f8 e16 d  e fs g8~ |
    g8 fs4 e8  fs g! a[ g] |
    fs4 e d2 |
  }
  \repeat volta 2 {
    \barNumberCheck 9
    fs8 d e fs  g d g a |
    b8 e, a4~  a8 g16 fs  g8 r |
    r e4 d16 c  f8 e16 ds e8 r |
    \appoggiatura { \slurDown fs,16 } e8. fs16  ds4\prallprall e8 r b'4~ |
    b8 a4 gs8  a c16 b  c e d c |
    b4 cs d2~ |
    d8 g fs e  d g16 fs  g a b8 |
    e,8 a  fs8.\prallprall g16 g2 | \fermataOverBarline
  }
}

rightHandLower = \relative {
  \repeat volta 2 {
    \voiceFour s1 |
    g'8 fs g a  b fs b a |
    g8 b e4~  e8 fs16 e  d4 |
    e8 d e fs  g d g fs |
    cs8 b cs ds  e b e d |
    a8 g a b  c g c b |
    a8 b16 cs  d4~  d8 cs16 b  cs d e8~ |
    e8 d4 cs8 d2 |
  }
  \repeat volta 2 {
    s1 |
    d8 b cs ds  e b e fs |
    g cs, f4-\tieShapeA ^~  
      << { \hideNoteHead f8 s } \new Voice { \voiceFour b,16 a g fs! } >>
      g a b g |
    r8 c-\tieShapeB ~  c b16 a  g fs e ds  e fs g e |
    \appoggiatura { \slurUp d!16 } c8. d16  b4\prall c8 r  g'4~ |
    g8 fs4 e8  fs a16 g  a c b a |
    g4 a b2~ |
    b8 e d c  b2 |
  }
}

rightHand = {
  \global
  <<
    \new Voice \rightHandUpper
    \new Voice \rightHandLower
  >>
}

leftHand = \relative {
  \global
  \clef bass
  \repeat volta 2 {
    g,4 g'~  g8 fs16 e  fs8 d |
    g8 a b c  d4. ds8 |
    e4 \clef treble  r8 c  g d'  g a16 b |
    c8 b a d  g,2~ |
    g8 \clef bass g,4 fs8  e e'16 ds  e4~ |
    e8 e,4 d8  c c'16 b  c d e d |
    cs16 a d cs  b a b gs  a b a g  fs e d cs |
    d16 cs b a  g e a8  d, fs16 a  d4 |
  }
  \repeat volta 2 {
    d8 d'4 c!8  b16 a b c  b a g fs |
    g8 g'4 fs8  e16 ds e fs  e d c! b |
    as16 e' fs g  a!8 a,!  g16 a b g  e fs g e |
    c'8 a b b,  e,4 r8 e'~ |
    e8 c d e  a, a'  e16 d e fs |
    g16 a b g  a fs g a  d, e fs g  fs e d c |
    b g a b  c d e fs  g a b a  g fs e d |
    c b c a  d8 d,  g b16 d  g4 | \fermataUnderBarline
  }
}

forceBreaks = {
  s1 * 4 \break
  s1 * 3 \break
  s1 * 3 \break
  s1 * 3 \break
}

varNineNotes =
\score {
  \header {
    piece = \markup \large \bold \column {
      "VARIATIO 9 a 1 Clav."
      "Canone alla Terza"
    }
  }
  \keepWithTag layout  
  \new PianoStaff <<
    \new Staff = "upper" \rightHand
    \new Staff = "lower" \leftHand
    \new Devnull \forceBreaks
  >>
  \layout {}
}

\include "articulate.ly"

varNineMidi =
\book {
  \bookOutputName "variation-09-bwv-988"
  \score {
    \keepWithTag midi
    \articulate <<
      \new Staff = "upper" << \rightHand >>
      \new Staff = "lower" << \leftHand >>
    >>
    \midi {
      \tempo 4 = 62
    }
  }
}
