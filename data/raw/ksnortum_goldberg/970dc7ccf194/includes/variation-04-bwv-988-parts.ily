%...+....1....+....2....+....3....+....4....+....5....+....6....+....7....+....

\version "2.24.0"
\language "english"

\include "global-variables.ily"

%%% Positions and shapes %%%

moveMMRestA = \once \override MultiMeasureRest.staff-position = 4.5

%%% Music %%%

global = {
  \time 3/8
  \key g \major
}

rightHandUpper = \relative {
  \repeat volta 2 {
    r8 b' g |
    \voiceOne d' a d |
    g4.~ |
    g8 fs r |
    \oneVoice R4. |
    \voiceOne R4. |
    r8 a, c~ |
    c16 a b8 r |
    
    \barNumberCheck 9
    b8\rest e g |
    cs, a'4 |
    d,8 g4~ |
    g8 fs e~ |
    e8 d c!~ |
    c8 b4 |
    a8 d cs~ |
    \alternative {
      { cs8 d r | }
      { 
        \barNumberCheck 17
        \once \omit Accidental cs8\repeatTie d r | 
      }
    }
  }
  \repeat volta 2 {
    b8\rest fs' d |
    g8 b4~ |
    b8 a16 g fs e |
    ds16 e fs4~ |
    fs8 e g |
    cs,8 ds e~ |
    e8 ds16 cs b a |
    
    \barNumberCheck 25
    g16\prall fs e8 r |
    r8 c' e |
    a,8 b d |
    g,8 c4~ |
    c8 d c |
    b16 c d4~ |
    d16 c d c b a |
    d8 g, fs8~ |
    \alternative {
      { fs8 g r | }
      { fs8\repeatTie g \oneVoice r | \fermataOverBarline }
    }
  }
  \bar "|."
}

rightHandLower = \relative {
  \repeat volta 2 {
    s4. |
    \voiceFour r8 d' fs |
    b,8 g' c |
    b16 g a8 r |
    s4. |
    r8 c, e |
    a,8 d4~ |
    d8 g r |
    
    \barNumberCheck 9
    s4. * 2 |
    r8 cs e |
    a,4 g8~ |
    g8 fs a |
    d,8 e g |
    cs,8 a' g~ |
    \alternative {
      { g16 e fs8 r | }
      {
        \barNumberCheck 17
        g16\repeatTie e fs8 r |
      }
    }
  }
  \repeat volta 2 {
    s4. |
    r8 d' b |
    g8 a c |
    fs,4 r8 |
    r8 b g |
    e8 fs g |
    fs4. |
    
    \barNumberCheck 25
    e4 r8 |
    r8 a c |
    fs,8 g b |
    e,8 a4~ |
    a8 fs a~ |
    a8 g b |
    e,4. |
    a,8 d c~ |
    \alternative {
      { c16 a b8 r | }
      { c16\repeatTie a b8 s | }
    }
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
    s4. * 2 |
    \voiceThree r8 b g |
    d'4 r8 |
    r8 g, b |
    e,8 a g~ |
    g8 fs16 e fs8 |
    g8 d r |
    
    \barNumberCheck 9
    \moveMMRestA R4. |
    r8 d' fs |
    b,8 e r |
    r8 cs e |
    a,4.~ |
    a8 g b |
    e,8 fs e |
    \alternative {
      { d4 r8 | }
      { 
        \barNumberCheck 17
        d4 r8 |
      }
    }
  }
  \repeat volta 2 {
    s4. |
    r8 d' g |
    e8 c4~ |
    c8 b16 a g fs |
    g16 a b4~ |
    b8 a b |
    c8 b4~ |
    
    \barNumberCheck 25
    b8 g b |
    e,8 a16 g fs g |
    d'4. |
    c8 fs, a |
    d,4.~ |
    d4 g8~ |
    g8 a c |
    fs,8 g a |
    \alternative {
      { g4 r8 | }
      { g4 s8 | }
    }
  }
}

leftHandLower = \relative {
  \repeat volta 2 {
    g4. |
    fs4. |
    \voiceTwo e4. |
    r8 d fs |
    b,4. |
    c4.
    d4. |
    r8 b d |
    
    \barNumberCheck 9
    g,8 g'4~ |
    g8 fs4~ |
    fs8 e g |
    cs,8 a' cs |
    fs,4. |
    g8 g,4~ |
    g8 fs a |
    \alternative {
      { d,8. d'16 e fs | }
      { 
        \barNumberCheck 17
        d,8. a''16 b cs |
      }
    }
  }
  \repeat volta 2 {
    d4 c!8 |
    b4 g8 |
    c8 fs, a |
    b8 ds, b |
    e8 g e |
    a8 fs e |
    a8 b b, |
    
    \barNumberCheck 25
    e4 d8 |
    c4.~ |
    c8 b4~ |
    b8 a c |
    fs,8 d fs |
    g8 b g |
    c4.~ |
    c8 b d |
    \alternative {
      { g,8. a'16 b c | }
      { g,4 \oneVoice r8 | \fermataUnderBarline }
    }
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
  s4. * 8 \break
  s4. * 7 \break
  s4. * 6 \break
  s4. * 7 \break
}

varFourNotes =
\score {
  \header {
    piece = \markup \large \bold "VARIATIO 4 a 1 Clav."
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

varFourMidi =
\book {
  \bookOutputName "variation-04-bwv-988"
  \score {
    \keepWithTag midi
    \articulate <<
      \new Staff = "upper" << \rightHand >>
      \new Staff = "lower" << \leftHand >>
    >>
    \midi {
      \tempo 4. = 58
    }
  }
}
