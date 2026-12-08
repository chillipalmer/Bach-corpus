%...+....1....+....2....+....3....+....4....+....5....+....6....+....7....+....

\version "2.24.0"
\language "english"

\include "global-variables.ily"

%%% Positions and shapes %%%

slurShapeA = \shape #'((0 . 0) (0 . -0.5) (12 . -0.5) (12 . 0)) \etc
slurShapeB = \shape #'((0 . 0) (0 . -0.5) (12 . -0.5) (12 . 0)) \etc

tieShapeA = \shape #'((0.5 . 0.5) (0.5 . 0) (0 . 0) (0 . 0)) \etc
tieShapeB = \shape #'((0 . 0) (0 . -2) (0 . -1) (0 . 0)) \etc
tieShapeC = \shape #'((0 . 0) (0 . -1.5) (0 . -1.5) (0 . 0)) \etc

beamPositionsA = \once \override Beam.positions = #'(1 . 0)

forceHShiftA = \once \override NoteColumn.force-hshift = 0.25

moveDottedNoteA = \once {
  \override NoteColumn.force-hshift = -1.7
  \override Dots.extra-offset = #'(-0.5 . 0.15)
}

%%% Music %%%

global = {
  \time 3/8
  \key g \major
}

rightHandUpper = \relative {
  s4. |
  \repeat volta 2 {
    \voiceOne a''4.~ |
    a8 g16 fs e d |
    \moveDottedNoteA c4.~ |
    c8 b16 a g fs |
    e4.~ |
    e8 d16 c b a |
    b4.~ |
    
    \barNumberCheck 9
    b16 a c b a g |
    a8 a'4~ |
    a8 g16 fs e d |
    cs16 e a b! c!8~ |
    c8 b16 a g fs |
    e4.~ |
    e16 d cs e d cs |
    \alternative {
      { 
        \beamPositionsA d c! b a g \staffDown fs |
        
        \barNumberCheck 17
        \staffUp \oneVoice g''4.-\slurShapeA _\laissezVibrer |
      }
      { d,4. | } 
    }
  }
  s4. |
  \repeat volta 2 {
    \voiceOne \moveDottedNoteA b''4.~ |
    b8 a16 g fs e |
    ds8 d4~ |
    d8 c16 b a g |
    \moveDottedNoteA fs4.~ |
    
    \barNumberCheck 25
    fs16 e ds fs e ds |
    e16 d! c! b a gs |
    \forceHShiftA a8 c\rest c\rest |
    \moveDottedNoteA d4.~ |
    d16 b c a c e |
    \moveDottedNoteA fs4.~ |
    fs16 ds e c e g |
    \moveDottedNoteA a4.~ |
    
    \barNumberCheck 33
    a16 g fs a g fs |
    \alternative {
      { 
        g16 fs e d c b |
        a8 a\rest a\rest |
      }
      { g'4. | \fermataOverBarline }
    }
  }
  \bar "|."
}

rightHandLower = \relative {
  g''4._~ |
  \repeat volta 2 {
    \voiceFour g8 fs16 e d c |
    b4.~ |
    b8 a16 g fs e |
    d4.~ |
    d8 \voiceDown c16 b a g |
    a4.~ |
    a16 g b a g fs |
    
    \barNumberCheck 9
    g8 \voiceUp g'4~ |
    g8 fs16 e d c! |
    b16 d g a bf8~ |
    bf8 a16 g fs e |
    d4.~ |
    d16 \voiceDown cs b d cs b |
    cs b a g fs e |
    \alternative {
      { 
        fs8 r r |
        
        \barNumberCheck 17
        g8 r r |
      }
      { fs4. | } 
    }
  }
  \voiceUp a''4.~
  \repeat volta 2 {
    a8 g16 fs e d |
    cs8 c4~ |
    c8 b16 a gs fs |
    e4.~ |
    e16 ds cs e ds cs |
    
    \barNumberCheck 25
    ds16 cs b a! g fs |
    g8 r r |
    c4.-\tieShapeA ~ |
    c16 a b g b d |
    e4.-\tieShapeB ~ |
    e16 cs d b d fs |
    g4.-\tieShapeC ~ |
    g16 fs e g fs e |
    
    \barNumberCheck 33
    fs16 e d c! b a |
    \alternative {
      { 
        g8 r r |
        a''4.-\slurShapeB \laissezVibrer |
      }
      { b,,4. }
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

leftHand = \relative {
  \global
  \clef bass
  g,16 fs g a b g |
  \repeat volta 2 {
    d'16 c d e fs d |
    g fs e fs g e |
    a g fs g a fs |
    b a g a b g |
    \voiceTwo c b a g fs e |
    fs16 e fs d e fs |
    g16 e d c b a |
    
    \barNumberCheck 9
    g16 fs' e d c b |
    cs16 a d e fs d |
    g16 fs e fs g e |
    a16 g fs g a fs |
    b16 a g a b a |
    gs8 gs, r |
    a8 a, r |
    \alternative {
      { 
        d8 d'16 c b a |
        
        \barNumberCheck 17
        g16 fs g a b g |
      }
      { d8 fs a | } 
    }
  }
  \oneVoice d16 cs d e fs d |
  \repeat volta 2 {
    g16 fs e fs g e |
    a16 g fs g a fs |
    b16 a gs a b gs |
    c16 b a b c b |
    as8 as, r |
    
    \barNumberCheck 25
    b8 b, r |
    e8 e'16 d c b |
    a16 c e g fs e |
    fs8 g, r |
    g'8 a, r |
    a'8 b, r |
    b'8 c, r |
    cs8 cs, cs' |
    
    \barNumberCheck 33
    d8 d, d' |
    \alternative {
      { 
        g,8 g'16 fs e g |
        fs16 e d e fs d |
      }
      { g,8 d' g | \fermataUnderBarline }
    }
  }
}

forceBreaks = {
  s4. * 6 \break
  s4. * 6 \break
  s4. * 6 \break
  s4. * 6 \break
  s4. * 6 \break
}

varSixNotes =
\score {
  \header {
    piece = \markup \large \bold \column {
      "VARIATIO 6 a 1 Clav."
      "Canone alla Seconda"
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

varSixMidi =
\book {
  \bookOutputName "variation-06-bwv-988"
  \score {
    \keepWithTag midi
    \articulate <<
      \new Staff = "upper" << \rightHand >>
      \new Staff = "lower" << \leftHand >>
    >>
    \midi {
      \tempo 8 = 120
    }
  }
}
