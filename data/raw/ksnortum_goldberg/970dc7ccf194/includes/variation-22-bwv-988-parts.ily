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
    s1 * 4 |
    \voiceOne r2 d''~ |
    d4 c8 b c4 e |
    a,4 d2 c4~ |
    c4 b8 a b2~ |
    
    \barNumberCheck 9
    b4 b8 a b4 e |
    cs4 a'2  g8 fs |
    g1~\prallprall |
    g1~ |
    g4 fs8 e fs4 a |
    d,2 g~ |
    g4 fs e2 |
    d1 |
  }
  \repeat volta 2 {
    \barNumberCheck 17
    r2 a'~ |
    a4 g8 fs g4 b |
    e,1~ |
    e4 ds8 cs ds4 fs |
    b4 b, b'2~ |
    b4 a8 g a4 c |
    fs,4 g a2~ |
    a4 g8 fs g4 b |
    
    \barNumberCheck 25
    e,1 |
    d1 |
    c1 |
    r2 d2~ |
    d4 c8 b c4 e |
    a,2~  a8 e' d e |
    a,4 d2 c4~ |
    c4 b8 a b2 | \fermataOverBarline
  }
}

rightHandLower = \relative {
  \tempo "Alla breve"
  \repeat volta 2 {
    R1 * 2
    r2 \voiceFour g'~ |
    g4 fs8 e fs4 a |
    d,2. f4 |
    e2. g4~ |
    g4 fs8 e fs4 a~ |
    a4 g8 fs g4 b |
    
    \barNumberCheck 9
    e,2 b' |
    a2 d |
    e1~ |
    e1~ |
    e4 d8 cs d4 fs |
    b,2. e8 d |
    e4 d2 cs4 |
    d4 a8 g a2 |
  }
  \repeat volta 2 {
    \barNumberCheck 17
    R1 |
    r2 b2~ |
    b4 a8 g a4 c |
    fs,2 b |
    r2 g'~ |
    g4 fs8 e fs4 a |
    ds,4 e2 ds4 |
    e2 b~ |
    
    \barNumberCheck 25
    b4 a8 g a4 c |
    fs,4 d g2~ |
    g4 fs8 e fs4 a |
    d,2 r |
    r2 g~ |
    g4 g8 fs g2~ |
    g4 fs8 e fs4 a~ |
    a4 g8 fs g2 |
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
    \voiceThree r2 e'~ |
    e4 d8 cs d2~ |
    d4 cs8 b cs4 e |
    a,1~ |
    a4 g8 fs g2~ |
    g4 e a2~ |
    a4 a8 g a4 fs |
    d'2 r |
    
    \barNumberCheck 9
    r2 e2~ |
    e4 d8 cs d2~ |
    d4 cs8 b cs4 e |
    a,1 |
    r2 a~ |
    a4 g8 fs g4 b |
    cs,4 d e8 fs g4~ |
    g4 fs8 e fs2 |
  }
  \repeat volta 2 {
    \barNumberCheck 17
    s1 * 3 |
    r2 fs'2~ |
    fs4 e8 ds e4 g |
    c,4 e a2~ |
    a4 g fs2 |
    e2 r |
    
    \barNumberCheck 25
    s1 * 2 |
    r2 c~ |
    c4 b8a b4 d |
    g,2. b4 |
    e,2 a~ |
    a4 a8 g a4 fs |
    d'1 |
  }
}

leftHandLower = \relative {
  \repeat volta 2 {
    \voiceTwo
    g1 |
    fs1 |
    e1 |
    d2. c4 |
    b1 |
    c1 |
    d1 |
    g,1~ |
    
    \barNumberCheck 9
    g4 g'8 fs g2~ |
    g4 fs8 e fs4 b |
    e,2. d4~ |
    d4 cs8 b cs4 e |
    fs,2 fs' |
    g,2 e' |
    a,1 |
    d1 |
  }
  \repeat volta 2 {
    \barNumberCheck 17
    d'2. c4 |
    b4 d g g, |
    c4 e c a |
    b4 b, b' a |
    g1 |
    a1 |
    b1 |
    e,2. d4 |
    
    \barNumberCheck 25
    c2 c'~ |
    c4 b8 a b4 e |
    a,2. g4 |
    fs2 g |
    e2. d4 |
    c2 cs |
    d1 |
    g,1 | \fermataUnderBarline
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
  s1 * 6 \break
  s1 * 5 \break
  s1 * 5 \break
  s1 * 5 \break
  s1 * 6 \break
}

varTwentyTwoNotes =
\score {
  \header {
    piece = \markup \large \bold "VARIATIO 22 a 1 Clav."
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

varTwentyTwoMidi =
\book {
  \bookOutputName "variation-22-bwv-988"
  \score {
    \keepWithTag midi
    \articulate <<
      \new Staff = "upper" << \rightHand >>
      \new Staff = "lower" << \leftHand >>
    >>
    \midi {
      \tempo 2 = 88
    }
  }
}
