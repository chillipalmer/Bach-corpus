%...+....1....+....2....+....3....+....4....+....5....+....6....+....7....+....

\version "2.24.0"
\language "english"

\include "global-variables.ily"

global = {
  \time 2/2
  \key g \major
}

rightHandUpper = \relative {
  \repeat volta 2 {
    R1 * 8 |
    
    \barNumberCheck 9
    g''2\mordent g4.\prallprall fs16 g |
    a4 fs d fs |
    \voiceOne b,4 e e, d' |
    cs4\prallprall b8 cs  a b cs a |
    d4 d, d'2~ |
    d4 d, d'2~ |
    d2 cs |
    d1 |
  }
  \repeat volta 2 {
    \barNumberCheck 17
    \oneVoice fs2\mordent fs4.\prallprall e16 fs |
    g4 d b d |
    c4 f f, e' |
    ds4\prallprall cs8 ds  b cs ds b |
    \voiceOne e4 e, e'2~ |
    e4 e, e'2~ |
    e2 ds |
    e2~  e8 d cs b |
    
    \barNumberCheck 25
    a4 g'2 f8 e |
    f2. e8 d |
    e2. fs!8 g |
    a8 b g a  fs4 a~ |
    a4 g8 fs g4 b,~ |
    b4 a8 b c2~ |
    c4 b a2 |
    g1 | \fermataOverBarline
  }
}

rightHandLower = \relative {
  \repeat volta 2 {
    s1 * 8
    
    \barNumberCheck 9
    s1 * 3 |
    \voiceFour R1 |
    a'2 a4.\prallprall g16 a |
    b4 g e g |
    e4 a a, g' |
    fs4\prallprall e8 fs d2 |
  }
  \repeat volta 2 {
    \barNumberCheck 17
    s1 * 4 |
    b'2 b4.\prallprall a16 b |
    c4 a fs a |
    fs4 b b, a' |
    g4\prallprall fs8 g  e2~ |
    
    \barNumberCheck 25
    e4 r a2~ |
    a4 d b g~ |
    g4 c8 b c2~ |
    c2. c4 |
    b2 r4 g |
    e2. a8 g |
    fs4 g~ g fs |
    g8 d c d  b2 |
  }
}

rightHand = {
  \global
  <<
    \new Voice \rightHandUpper
    \new Voice \rightHandLower
  >>
}

leftHandUpper = \relative {
  \repeat volta 2 {
    s1 * 4 |
    \voiceThree d'2\mordent d4.\prallprall c16 d |
    e4 c a c |
    a4 d d, c' |
    b4\prallprall a8 b  g b a c |
    
    \barNumberCheck 9
    b8 a b4 e2~ |
    e4 a, d2~ |
    d4 b e2~ |
    e4 d cs e |
    a,8 b a g  fs2 |
    g2 r |
    r4 e a2~ |
    a8 a g a  fs2 |
  }
  \repeat volta 2 {
    \barNumberCheck 17
    s1 * 8 |
    
    \barNumberCheck 25
    s1 * 4 |
    d'2 d4.\prallprall c16 d |
    e4 c a c |
    a4 d d, c' |
    b4\prallprall a8 b g2 |
  }
}

leftHandLower = \relative {
  \repeat volta 2 {
    \stemDown g2\mordent g4.\prallprall fs16 g |
    a4 fs d fs |
    e4 a a, g' |
    fs4\prallprall e8 fs  d e c d |
    \voiceTwo b8 d e fs  g4 b, |
    c2 r4 a |
    fs2 r4 d |
    g4 d' b d |
    
    \barNumberCheck 9
    g2 r4 e |
    fs2 r4 d |
    g2 r4 e |
    a2 r4 g |
    fs2 r4 d |
    g,4 b g e |
    a2 r4 a |
    d1 |
  }
  \repeat volta 2 {
    \barNumberCheck 17
    \oneVoice d8 e fs g  a4 c, |
    b8 d e fs  g a b4~ |
    b4 a8 gs  a2~ |
    a4 fs! b a |
    g8 a b a  g fs g e |
    a8 b c b  a g a fs |
    b8 a g a  b a b b, |
    e8 b a b  g fs g e |
    
    \barNumberCheck 25
    cs'2\mordent cs4.\prallprall b16 cs |
    d4 b g b |
    c4 e a, g' |
    fs4\prallprall e8 fs  d e fs d |
    \voiceTwo g4 a b g |
    c,2 r4 a' |
    d,2 r4 d |
    g2 g, | \fermataUnderBarline
  }
}

leftHand = {
  \global
  \clef bass
  <<
    \new Voice \leftHandUpper
    \new Voice \leftHandLower
  >>
}

forceBreaks = {
  s1 * 5 \break
  s1 * 6 \break
  s1 * 5 \break
  s1 * 5 \break
  s1 * 5 \break
}

varTenNotes =
\score {
  \header {
    piece = \markup \large \bold \column {
      "VARIATIO 10 a 1 Clav."
      "Fughetta"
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

varTenMidi =
\book {
  \bookOutputName "variation-10-bwv-988"
  \score {
    \keepWithTag midi
    \articulate <<
      \new Staff = "upper" << \rightHand >>
      \new Staff = "lower" << \leftHand >>
    >>
    \midi {
      \tempo 2 = 76
    }
  }
}
