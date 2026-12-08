%...+....1....+....2....+....3....+....4....+....5....+....6....+....7....+....

\version "2.24.0"
\language "english"

\include "global-variables.ily"

global = {
  \time 3/8
  \key g \major
}

rightHandUpper = \relative {
  \repeat volta 2 {
    \voiceOne d''8 d4~ |
    d8 d4~ |
    d8 d cs |
    d4 r8 |
    g16 fs g d b d |
    e16 d e c a c |
    d16 c d e d c |
    b a b c b a |
    
    \barNumberCheck 9
    g8 g'4~ |
    g8 fs4~ |
    fs8 e d |
    cs16 d e4~ |
    e8 d c!~ |
    c8 b g'~ |
    g16 e fs d e cs |
    d4. |
  }
  \repeat volta 2 {
    \barNumberCheck 17
    \oneVoice fs16 e fs d a d |
    \voiceOne g16 fs g d b d |
    e16 ds e g fs e |
    ds16 e fs ds b ds |
    e8 e4~ |
    e8 e4~ |
    e8 e ds |
    e4 r8 |
    
    \barNumberCheck 25
    r8 e16 c a c |
    d4.~ 
    d8 c16 b c8~ |
    c8 d16 c b a |
    \oneVoice d16 c d b g b |
    e16 d e c a c |
    fs16 e fs a d, fs |
    g16 fs g d b g | \fermataOverBarline
  }
}

rightHandLower = \relative {
  \repeat volta 2 {
    \voiceFour b'16 a b g d g |
    a16 g a fs d fs |
    g16 fs g b a g |
    fs16 e fs g a fs |
    g8 g4~ |
    g8 g4~ |
    g8 g fs |
    g4 r8 |
    
    \barNumberCheck 9
    r8 r d' |
    cs4 c8 |
    b8 e, gs |
    a4 g!8 |
    fs4 a8 |
    d,8 g b |
    cs8 a g~ |
    g8 fs4 |
  }
  \repeat volta 2 {
    \barNumberCheck 17
    \voiceDown d8 d4~ |
    d8 b \voiceUp g'~ |
    g8 g c |
    fs,8 r r |
    b16 a b g e g |
    c16 b c a fs a |
    b16 a b c b a |
    g16 fs g a b g |
    
    \barNumberCheck 25
    e4 r8 |
    r8 d16 g b g |
    e4. |
    d8 r r |
    \voiceDown g,8 g4~ |
    g8 c, c'~ |
    c8 a c~ |
    c8 b4 |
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
    g8 g, g' |
    fs8 fs, fs' |
    e8 e, e' |
    d8 d, c'! |
    b8 b' g |
    c8 c, c' |
    b16 a b c d8 |
    g,8 g,16 d' g a |
    
    \barNumberCheck 9
    b16 a b g e g |
    a16 g a fs d fs |
    g16 fs g e b e |
    g!16 fs g e cs e |
    a16 g a fs d fs |
    b16 a b g e g |
    a8 a, a' |
    d16 cs d a fs d |
  }
  \repeat volta 2 {
    \barNumberCheck 17
    \voiceTwo d'8 d, c'! |
    b8 g b |
    \oneVoice c8 b a |
    b8 a16 g a fs |
    g8 e g |
    a8 a, a' |
    g16 fs g a b8 |
    e,8 e' d |
    
    \barNumberCheck 25
    c16 b c a fs a |
    b16 a b g e g |
    a16 g a c e, g |
    fs16 e fs a d, fs |
    \voiceTwo b,8 g b |
    c8 a c |
    d8 c d |
    g4. | \fermataUnderBarline
  }
}

forceBreaks = {
  s4. * 5 \break
  s4. * 6 \break
  s4. * 5 \break
  s4. * 5 \break
  s4. * 6 \break
}

varNinteenNotes =
\score {
  \header {
    piece = \markup \large \bold "VARIATIO 19 a 1 Clav."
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

varNinteenMidi =
\book {
  \bookOutputName "variation-19-bwv-988"
  \score {
    \keepWithTag midi
    \articulate <<
      \new Staff = "upper" << \rightHand >>
      \new Staff = "lower" << \leftHand >>
    >>
    \midi {
      \tempo 8 = 132
    }
  }
}
