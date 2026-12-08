%...+....1....+....2....+....3....+....4....+....5....+....6....+....7....+....

\version "2.24.0"
\language "english"

\include "global-variables.ily"

%%% Positions and shapes %%%

tieShapeA = \shape #'((0 . 0) (0 . -1) (0 . -1) (0 . 0)) \etc
tieShapeB = \shape #'((0.75 . -0.6) (0 . -1) (0 . -1) (-0.4 . -0.5)) \etc
tieShapeC = \shape #'((0.9 . 0.4) (0 . -1) (0 . -0.75) (0 . 0)) \etc
tieShapeD = \shape #'((0 . 0) (0 . 0) (-0.25 . 0) (-0.25 . -0.25)) \etc

forceHShiftA = \once \override NoteColumn.force-hshift = 1.4
forceHShiftB = \once \override NoteColumn.force-hshift = 0.25

%%% Music %%%

global = {
  \time 12/8
  \key g \major
}

rightHandUpper = \relative {
  \repeat volta 2 {
    s1. |
    \voiceOne \forceHShiftB g'4. g'~  g8 a16 g fs g  a8 r r |
    r8 d,16 c b a  b8 c16 b a b  g'8 a16 g fs g  c,8 fs a |
    b,4 g'8 g4 fs8 r r b a4 d,8~ |
    d16 e d c b8  g'4 fs8 r r b a4 d,8 |
    r8 r d  e b d  cs d e~  e cs a |
    d,8 e16 fs g a  b8 d cs  d4.~ d8 cs r |
    d4.~  d16 a g fs g e  fs2. |
  }
  \repeat volta 2 {
    \barNumberCheck 9
    r4. a'~ a16 b c a b c  b a g fs e ds |
    e8 fs g~  g fs e  ds4.-\tieShapeB ~ ds4 r8 |
    e8 fs g~  g fs e  ds4.~ ds4 r8 |
    r4. a~  a8 b16 a g fs  g a b g a b |
    e4.~  e16 fs g e fs g  c, d! e c d e  a, b c a b c |
    b16 c d b c d  g,4.-\tieShapeD ~  g8 g'4~  g8 fs a~ |
    a8 g f  e16 d c e d c  b4 b'8  a4 c8 |
    b4 d8  g, a fs  g2. | \fermataOverBarline
  }
}

rightHandLower = \relative {
  \repeat volta 2 {
    b'4.~  b16 c d c d e  a,4.~  a16 b c b c d |
    \voiceFour b4.^~  b16 c d c d e  a,4.~  a16 b c b c d |
    g,4. g'4.~ 
      << { \hideNoteHead g8 s4 } \new Voice { \voiceFour g,8 e' d } >> 
      \forceHShiftA a' r r |
    r8 d,16 c b a  b8 c16 b a b  g8 e' d  c fs a |
    b,4 \forceHShiftA g'8  e b d
      << 
        { s4. s4 \hideNoteHead d8~ } 
        \new Voice { \voiceFour cs d e~  e cs a } 
      >> |
    d16 e d c! b8  g4.~  g8 fs g  e a16 g fs e |
    r8 r \forceHShiftA d' g,4.~ g8 fs g  e a16 g fs e |
    d8 e16 fs g a  b8 d cs  d2. |
  }
  \repeat volta 2 {
    \barNumberCheck 9
    R1.
    r4. a'4.-\tieShapeA ~  a16 b c a b c  b a g fs e ds |
    r4. a4.~  a8 b16 a g fs  g a b g a b |
    e,8 fs16 g a b  c8 e, ds  e4. r |
    e8 fs16 g a b  c8 e, ds  e4. r |
    e'4.-\tieShapeC ~  e16 fs! g e fs g  c, d e c d e  a, b c a b c |
    b16 c d b c d  g,4.~ g8 g'4~  g8 fs a~ |
    a8 g f  e16 d c e d c  b2. |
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
    g,8 b d  g b e,  fs, a d  fs a d, |
    e,8 g b  e b cs  d, fs a  d fs a, |
    b16 a b c d8~  d16 g, a b c d  e d c b c e  fs, a g fs e d |
    g16 fs g a b c  d e a, b c a  b a g fs g8~  g16 fs e d e fs |
    g16 fs g a g fs  e fs g e fs g  a g a b a g  fs fs' g fs e fs |
    b,16 a b c! d b  cs d e d cs b  a e' d cs d b  cs a b cs d e |
    fs16 b, cs d e fs  g fs e d e as,  b cs d cs b a  g fs g b a g |
    fs16 a g fs e d  g8 e a  d,16 fs a d a fs  d4. |
  }
  \repeat volta 2 {
    \barNumberCheck 9
    d'8 fs a  d c16 b a g  fs8 a d,  g a b |
    c16 d! c b a g  fs e fs g a fs  b8 fs g  a16 c b a g fs |
    g16 a g fs e d  c b a b c a  b8 fs' b~  b g e |
    c'16 d c b a g  fs e fs b a b  e,8 g b  e e, d |
    c8 c' b  a4.~  a8 c a  fs d d' |
    g,16 a g f e d  c8 e c  a16 b c a b c  d8 d, fs' |
    g16 a b g a b  c8 e a,  d16 c b d c b  c b a g fs a |
    g16 fs e d c b  c8 a d  g,16 b d g d b  g4. | \fermataUnderBarline
  }
}

forceBreaks = {
  s1. * 2 \break
  s1. * 2 \break
  s1. * 2 \break
  s1. * 2 \break
  s1. * 2 \break
  s1. * 2 \break
  s1. * 2 \break
  s1. * 2 \break
}

varThreeNotes =
\score {
  \header {
    piece = \markup \large \bold \column {
      "VARIATIO 3 a 1 Clav."
      "Canone all' Unisuono"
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

varThreeMidi =
\book {
  \bookOutputName "variation-03-bwv-988"
  \score {
    \keepWithTag midi
    \articulate <<
      \new Staff = "upper" << \rightHand >>
      \new Staff = "lower" << \leftHand >>
    >>
    \midi {
      \tempo 4. = 63
    }
  }
}
