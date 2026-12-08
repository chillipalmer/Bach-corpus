%...+....1....+....2....+....3....+....4....+....5....+....6....+....7....+....

\version "2.24.0"
\language "english"

\include "global-variables.ily"

global = {
  \time 9/8
  \key g \major
}

rightHand = \relative {
  \global
  \mergeDifferentlyDottedOn
  \repeat volta 2 {
    g'4 fs8 g4 a8  b d cs |
    d4 a8 d4 e8 \grace { e16 } fs g fs e d8 |
    g8 b a  b g fs  g4.~ |
    \voiceOne g8 fs e  fs g a  d,4.~ |
    d8 g fs  g b a  b d16 c b a |
    b8 c16 b a g  a8 b16 a g fs  g8 a16 g fs e |
    d8 r r  g r r  fs r r |
    g8 r r  c, r r  b r r |
    
    \barNumberCheck 9
    R1*9/8 * 2 |
    \oneVoice r8 b' a  g a fs  e16 d cs8 d |
    \grace { d8 } cs4.~ cs8 d e  a, b cs |
    d4 fs8 g4 a8 \voiceOne b,4.~ |
    b8 a g a2.~ |
    \oneVoice a8 d cs  d16 e fs8 e  fs8 a16 g fs e |
    \voiceOne fs8 g16 fs e d  e8 fs16 e d cs  d4. |
  }
  \repeat volta 2 {
    \barNumberCheck 17
    R1*9/8 * 2 |
    \oneVoice a'2.~\downprall a4.~ |
    a8 g fs  g b a  b4 ds,8 |
    e8 g16 fs e d!  c8 e16 d c b  a8 c16 b a g |
    fs4 e'8  ds8 e\turn fs  b,4.~ |
    b8 ds e~  e16 d c b c8~  c16 b a g a8~ |
    a8 fs g  b4.~\mordent  b8 c d |
    
    \barNumberCheck 25
    e8 gs, b  a4.~  a8 b c |
    \voiceOne d8 fs, a  d,4 fs8  b4.~ |
    b4 ds,8  e fs g  fs g a |
    d,4. d d~ |
    \oneVoice d8 g fs  g a b  c d16 c b a |
    b8 c16 b a g  a8 b16 a g fs  g8 b16 a g fs |
    g8 r r  d r r  fs r r |
    g8 r r  c, r r  b4. | \fermataOverBarline
  }
}

leftHandUpper = \relative {
  \repeat volta 2 {
    s1*9/8 * 2 |
    \voiceThree g4 fs8 g4 a8  b d cs |
    d4 a8 \voiceUp d4 e8 \grace { e16 } fs g fs e d8 |
    g8 b a  b g fs  g4.~ |
    g8 fs e  fs g a  d,4.~ |
    d8 g fs  g b a  b d16 c b a |
    b8 c16 b a g  a8 b16 a g fs  g8 a16 g fs e |
    
    \barNumberCheck 9
    d8 b' a  g a fs  e16 d cs8 d |
    \grace { d8 } cs4.~  cs8 d e  a, b cs |
    \voiceDown d4 fs8  g4 a8  b,4.~ |
    b8 a gs a2.~ |
    a8 d cs  d16 e fs8 e  fs \voiceUp a16 g fs e |
    fs8 g16 fs e d  e8 fs16 e d cs  d8 e16 d cs b |
    \voiceDown a8 r r  d r r  cs r r |
    d8 r r \voiceUp g8 r r  fs4. |
  }
  \repeat volta 2 {
    \barNumberCheck 17
    a2.~\downprall a4.~ |
    a8 g fs  g b a  b4 \voiceDown ds,8 |
    e8 g16 fs e d!  c8 e16 d c b  a8 c16 b a g |
    fs4 e'8  ds8 e\turn fs  b,4. |
    b8 ds e~  e16 d c b c8  c16 b a g a8 |
    a8 fs g  r4. r |
    s1*9/8 * 2 |
    
    \barNumberCheck 25
    s1*9/8 |
    \voiceUp r4. b4.~  b8 c d |
    e8 \voiceDown gs, b  a4.~  a8 b c |
    \voiceUp d8 \voiceDown fs, a  d,4 fs8  b4.~ |
    b4 ds,8  e fs g  fs g a |
    d,4. d d~ |
    d8 g fs  g a b  c8 d16 c b a |
    b8 c16 b a g  a8 b16 a g fs  g4. |
  }
}

leftHandLower = \relative {
  \repeat volta 2 {
    g4. r8 r fs g4 e8 |
    fs4. r8 r a d,4 fs8 |
    \voiceTwo e2.~ e4 a8 |
    d,4. \oneVoice r4 r8 r4 c'8 |
    b4. r8 r d g,4 b8 |
    e4. r8 r a,  b a b |
    c8 b a  b d c  d4 d,8 |
    g4 g,8 g4 g'8  g fs16 e d c |
    
    \barNumberCheck 9
    b8 g a  b c d  g,4 g'8~ |
    g8 fs e  a4 g8  fs g a |
    \voiceTwo b4.~ b4 a8 g4 e8 |
    a,4 r8  r r g'  fs4 e8 |
    fs4 a8 b4 cs8 d4 d,8 |
    \oneVoice g4 b,8  cs8 d e  fs e fs |
    \voiceTwo g8 fs e  fs a g  a4 a,8 |
    d4 d,8 d4 d'8 d4. |
  }
  \repeat volta 2 {
    \barNumberCheck 17
    \oneVoice d8 fs a  d e16 d c b  c8 d16 c b a |
    b4.~ b8 c d \voiceTwo g, a b |
    c8 r r  a r r  fs r r |
    ds4 fs8  b4.~  b8 g a |
    g8 r r  e r r  c r r |
    a4 as8  b c'16 b a! g  a8 b16 a g fs |
    \oneVoice g8 a16 g fs e  c'8 ds, e  b e ds |
    e4.~\mordent e8 g b  e4 d8 |
    
    \barNumberCheck 25
    c4.~  c8 b c  fs, g a |
    b8 d, fs  b, c d  g, a b |
    \voiceTwo c4. c c~ |
    c8 d16 c b a  b8 c d  g, a b |
    e,8 r r  e' r r  a, r r |
    g8 a b  c b a  b g a |
    b4.~  b8 a g  d'4 d,8 |
    g4 g,8  g4 g'8  g4. | \fermataUnderBarline
  }
}

leftHand = {
  \global
  \clef bass
  \mergeDifferentlyDottedOn
  <<
    \new Voice \leftHandUpper
    \new Voice \leftHandLower
  >>
}

forceBreaks = {
  % page 1
  s1*9/8 * 3 \break
  s1*9/8 * 3 \break
  s1*9/8 * 3 \break
  \grace { s8 } s1*9/8 * 4 \break
  s1*9/8 * 3 \pageBreak
  
  % page 2
  s1*9/8 * 3 \break
  s1*9/8 * 3 \break
  s1*9/8 * 3 \break
  s1*9/8 * 4 \break
}

varTwentyFourNotes =
\score {
  \header {
    piece = \markup \large \bold \column {
      "VARIATIO 24"
      "Canone all' Ottava"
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

varTwentyFourMidi =
\book {
  \bookOutputName "variation-24-bwv-988"
  \score {
    \keepWithTag midi
    \articulate <<
      \new Staff = "upper" << \rightHand >>
      \new Staff = "lower" << \leftHand >>
    >>
    \midi {
      \tempo 4. = 72
    }
  }
}
