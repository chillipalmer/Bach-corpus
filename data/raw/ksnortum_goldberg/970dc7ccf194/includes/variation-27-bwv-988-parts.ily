%...+....1....+....2....+....3....+....4....+....5....+....6....+....7....+....

\version "2.24.0"
\language "english"

\include "global-variables.ily"

global = {
  \time 6/8
  \key g \major
}

rightHand = \relative {
  \global
  \repeat volta 2 {
    R2. |
    a'8 b16 cs d e  fs e d e fs8 |
    g,8 r r  e' r r |
    fs,8 g16 a b c  d e d c d8 |
    d8 r r  g, r r |
    c16 d c b a g  fs a c e d c |
    b16 c b a g fs  e g b d c b |
    a8 b\turn c  d, d'4~ |
    
    \barNumberCheck 9
    d16 fs e d cs b  cs d e cs d e |
    a,2.~\prallmordent |
    a16 a g fs e d  cs d e d e cs |
    fs8 r r  b, r r |
    b'16 c b a g fs  e g b d cs b |
    a16 b a g fs e  ds fs a c b a |
    g8 a\turn b~  b a g~ |
    g16 fs e d e cs  d4. |
  }
  \repeat volta 2 {
    \barNumberCheck 17
    a''8 g16 fs e d  c d e d c a' |
    b,8 r r  g' r r |
    c16 d c b a g  a b a g fs e |
    ds8 e\turn fs  b,4.~ |
    b16 a b d c b  c f c a f a |
    ds,16 e fs a g fs  g8 g8.\prallprall fs32 g |
    a16 b c b a8  a4.~\turn |
    a16 fs g a b c  d c b a gs fs |
    
    \barNumberCheck 25
    e16 gs a b c d  e d c d e8 |
    a,8 r r  fs' r r |
    b,8 c16 d e fs  g a g fs g e |
    c'16 b a g fs e  d4.~ |
    d16 c d e fs g  a e c a b c |
    fs,16 g a b c a  b d g8 r |
    r8 e d  c d16 c b a |
    b16 d b g a fs  g4.\mordent |
  }
}

leftHand = \relative {
  \global
  \clef bass
  \repeat volta 2 {
    g8 a16 b c d  e d c d e8 |
    fs,8 r r  d' r r |
    e,8 fs16 g a b  c! d c b c8 |
    c8 r r  fs, r r |
    b16 c b a g fs  e g b d c b |
    a16 b a g fs e  d fs a c b a |
    g8 a\turn b  c, c'4~ |
    c16 e d c b a  b c d b c d ||
    
    \barNumberCheck 9
    g,2.~\prallmordent |
    g16 g fs e d cs  b cs d cs d b |
    e8 r r  a, r r |
    a'16 b a g fs e  d fs a c b a |
    g16 a g fs e d  cs e g b a g |
    fs8 g\turn a~  a g fs~ |
    fs16 e d cs d b  cs4\prallprall~ cs16 b32 cs |
    d8 fs, a  d,4. |
  }
  \repeat volta 2 {
    \barNumberCheck 17
    R2. |
    \clef treble g''8 fs16 e d c  b c d c b g' |
    a,8 r r  fs' r r |
    b16 c b a g fs  g a g fs e d! |
    c8 d\turn e  \clef bass a,4.~ |
    a16 g a c b a  b e b g e g |
    cs,16 ds e g fs e  fs8 fs8.\prallprall e32 fs |
    g16 a b a g8  gs4.~\turn |
    
    \barNumberCheck 25
    gs16 e fs gs a b  c b a g fs e |
    d16 fs g a b c  d c b c d8 |
    g,8 r r  e' r r |
    \clef treble a,8 b16 c d e  fs g fs e fs d |
    b'16 a g fs e d  c4.~ |
    c16 b c d e fs  g d b g a b |
    \clef bass e,16 fs g a b g  a c fs8 r |
    r8 d c  b c16 b a g |
  }
}

forceBreaks = {
  % page 1
  s2. * 3 \break
  s2. * 3 \break
  s2. * 3 \break
  s2. * 3 \break
  s2. * 4 \pageBreak
  
  % page 2
  s2. * 4 \break
  s2. * 3 \break
  s2. * 3 \break
  s2. * 3 \break
}

varTwentySevenNotes =
\score {
  \header {
    piece = \markup \large \bold \column {
      "VARIATIO 27 a 2 Clav."
      "Canone alla Nona"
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

varTwentySevenMidi =
\book {
  \bookOutputName "variation-27-bwv-988"
  \score {
    \keepWithTag midi
    \articulate <<
      \new Staff = "upper" << \rightHand >>
      \new Staff = "lower" << \leftHand >>
    >>
    \midi {
      \tempo 4. = 69
    }
  }
}
