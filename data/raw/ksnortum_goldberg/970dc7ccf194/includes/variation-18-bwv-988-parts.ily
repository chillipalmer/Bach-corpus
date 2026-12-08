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
    \voiceOne r2 g''~ |
    g2 fs~ |
    fs4 g8 fs e2~ |
    e4 d8 cs d2 |
    r2 e~ |
    e4 d8 e fs2~ |
    fs4 a8 g a2~ |
    a8 g a fs  g2 |
    
    \barNumberCheck 9
    r2 e~ |
    e2 d~ |
    d4 e8 fs g2~ |
    g8 fs g e  fs2~ |
    fs4 fs e2~ |
    e4 e d2~ |
    d4 g cs,8 d e4~ |
    e2 d |
  }
  \repeat volta 2 {
    \barNumberCheck 17
    r2 a'~ |
    a2 g~ |
    g4 a8 b c2~ |
    c8 b c4 b2 |
    r2 e,~ |
    e2 ds4 e |
    fs2. e8 fs |
    g2~  g8 fs e d |
    
    \barNumberCheck 25
    c4 r a'2~ |
    a2 g~ |
    g4 a8 b c2~ |
    c8 b c a  b2~ |
    b4 b a2~ |
    a4 a g2~ |
    g4 c fs,8 g a4~ |
    a2 g | \fermataOverBarline
  }
}

rightHandLower = \relative {
  \repeat volta 2 {
    \voiceFour b'1
    a2. b8 a |
    g2. fs8 e |
    fs2 r |
    g2. fs8 g |
    a2. c8 b |
    c2~  c8 b c a |
    b2 r |
    
    \barNumberCheck 9
    g1 |
    fs2. g8 a |
    b2~  b8 a b g |
    a2. a4 |
    g2. g4 |
    fs2. b4 |
    e,8 fs g2. |
    fs1 |
  }
  \repeat volta 2 {
    \barNumberCheck 17
    c'1 |
    b2. c8 d |
    e2~ e8 ds e4 |
    ds2 r |
    g,1 |
    fs4 g a2~ |
    a4 g8 a b2~ |
    b8 a g fs  e4 r |
    
    \barNumberCheck 25
    c'1 |
    b2. c8 d |
    e2~  e8 d e c |
    d2. d4 |
    c2. c4 |
    b2. e4 |
    a,8 b c2. |
    b1 |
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
    r4 g8 a b4 c |
    d4 d, d'2 |
    r4 e8 d cs4 a |
    d4 d, d' c! |
    b\prall a8 b c4 c, |
    c'4 b8 c d4 a |
    d,4 fs8 e fs4 d |
    g4 d g, g'8 a |
    
    \barNumberCheck 9
    b4 a8 b cs4 b8 cs |
    d4 cs b a |
    g4 fs e d |
    cs4 b8 cs d4 cs8 d |
    b4 a8 b cs4 b8 cs |
    as4 gs8 as  b a g fs |
    g4 e a a, |
    d4 a' d2 |
  }
  \repeat volta 2 {
    \barNumberCheck 17
    r4 d8 e fs4 d |
    g4 g, g' a8 b |
    c4 b a g8 a |
    b4. a8  g fs e ds |
    e4 e'8 d! c4 b |
    a4 b8 c fs,4 g8 a |
    ds,4 e8 fs b,4 cs8 ds |
    e4 \clef treble e'8 ds e4 fs8 g |
    
    \barNumberCheck 25
    a4 g8 a fs4 e8 fs |
    g4 fs e d |
    \clef bass c4 b a g |
    fs4 e8 fs g4 fs8 g |
    e4 d8 e fs4 e8 fs |
    ds4 cs8 ds  e d c b |
    c4 a d d, |
    g4 d' g2 | \fermataUnderBarline
  }
}

forceBreaks = {
  % page 1
  s1 * 5 \break
  s1 * 5 \break
  s1 * 6 \break
  s1 * 6 \break
  s1 * 5 \break
}

varEighteenNotes =
\score {
  \header {
    piece = \markup \large \bold \column {
      "VARIATIO 18 a 1 Clav."
      "Canone alla Sexta"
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

varEighteenMidi =
\book {
  \bookOutputName "variation-18-bwv-988"
  \score {
    \keepWithTag midi
    \articulate <<
      \new Staff = "upper" << \rightHand >>
      \new Staff = "lower" << \leftHand >>
    >>
    \midi {
      \tempo 2 = 72
    }
  }
}
