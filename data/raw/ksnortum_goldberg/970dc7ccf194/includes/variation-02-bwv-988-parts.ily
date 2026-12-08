%...+....1....+....2....+....3....+....4....+....5....+....6....+....7....+....

\version "2.24.0"
\language "english"

\include "global-variables.ily"

%%% Positions and shapes %%%

tieShapeA = \shape #'((0 . 0) (0 . -1) (0 . -2) (0 . 0)) \etc
tieShapeB = \shape #'((0 . 0) (0 . -0.5) (0 . -1) (0 . 0)) \etc

mmRestPositionA = \once \override MultiMeasureRest.staff-position = 4

moveNoteA = \once \override Score.NoteColumn.force-hshift = 0.25
moveNoteB = \once \override Score.NoteColumn.X-offset = 0.25

%%% Music %%%

global = {
  \time 2/4
  \key g \major
}

rightHandUpper = \relative {
  \repeat volta 2 {
    s2 * 2 |
    \voiceOne g''4 c~\mordent |
    c8 b16 a  b a g fs |
    g4~  g16 f e d |
    e4~  e16 d c b |
    a4~  a16 c b a |
    b16 g' fs a  g fs e d |
    
    \barNumberCheck 9
    c'8( b) r4 |
    \mmRestPositionA R2 |
    b,16 ds e g  b4~ |
    b16 a g b  a g fs e |
    d4~  d16 c! b a |
    b4~  b16 a g fs |
    e4~  e16 g fs e |
    \alternative {
      { \moveNoteA d8 \oneVoice r r4 | }
      {
        \barNumberCheck 17
        \voiceOne \moveNoteA d4 \oneVoice r | 
      }
    }
  }
  \repeat volta 2 {
    \voiceOne a'4 a'~ |
    a16 g fs a  g fs e ds |
    e4 r8 fs |
    ds8 b r4 |
    e4~  e16 d c b |
    c4~  c16 b a g |
    fs4~  fs16 a! g fs |
    
    \barNumberCheck 25
    g4 r |
    e4 a~ |
    a16 g fs a  g fs e d |
    c4 c'~ |
    c16 b a c  b a g fs |
    b8 g b d |
    g4 c~ |
    c16 b a c  b a g fs |
    \alternative {
      { \moveNoteA g4 r | }
      { \moveNoteA g4 r | \fermataOverBarline }
    }
  }
  \bar "|."
}

rightHandLower = \relative {
  \repeat volta 2 {
    b'4 e~\mordent |
    e8 d16 c  d c b a |
    \voiceFour g4 r8 a' |
    fs8 d r4 |
    r16 d c e  d8 b~ |
    b16 a g b  a8 g~ |
    g16 fs e g  fs4 |
    g8 r r4 |
    
    \barNumberCheck 9
    \voiceDown g16( \voiceUp a b d)  e4~ |
    e16 d cs e  d cs b a |
    g4 r8 g' |
    e8 cs r4 |
    r16 a g b  a8 fs~ |
    fs16 e d fs  e8 d~ |
    d16 cs b d  cs4 |
    \alternative {
      { \moveNoteA d8 s4. | }
      {
        \barNumberCheck 17
        \moveNoteA d4 s | 
      }
    }
  }
  \repeat volta 2 {
    r16 fs' e g  fs e d c! |
    d4 r8 b |
    g8 e a4~ |
    a16 g fs a g fs e ds |
    e16 b' a c  b8 g~ |
    g16 fs e g  fs8 e~ |
    e16 ds cs e  ds4 |
    
    \barNumberCheck 25
    e4 b'~ |
    b16 a g b  a g fs e |
    d4 g-\tieShapeA ~ |
    g16 fs e g  fs e d c |
    d4 r |
    d'4 f-\tieShapeB ~ |
    f16 e d f  e g fs g |
    a8 d,~  d16 c b a |
    \alternative {
      { \moveNoteA b4 r | }
      { \moveNoteA b4 r | }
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
  \beamEighthNotes.24
  \clef bass 
  \repeat volta 2 {
    g8 fs g e |
    fs8 e fs d |
    e8 d e c |
    d8 d,  d'16 c b a |
    b8 a b g |
    c8 b c a |
    d8 c d d, |
    g8 g' b d |
    
    \barNumberCheck 9
    g8 fs g e |
    fs8 e fs d |
    e8 d! e b |
    cs8 e16 d  cs b a g |
    fs8 e fs d |
    g8 fs g e |
    a8 g a a, |
    \alternative {
      { \moveNoteB d8 d'16 c!  d c b a | }
      {
        \barNumberCheck 17
        \moveNoteB d,8 a d,4 | 
      }
    }
  }
  \repeat volta 2 {
    d''8 cs d a |
    b8 a b g |
    c16 c, b d  c b a c |
    b16 b' a c  b a g fs |
    g8 fs g e |
    a g a fs |
    b8 as b b, |
    
    \barNumberCheck 25
    e,16 e'ds fs  e d c! b |
    c8 b c a' |
    b,8 a b g' |
    a,8 g a g'|
    fs16 d c e  d c b a |
    g16 g' f a  g f e d |
    c16 c' b d  c b a g |
    fs16 g fs a  b,8 d |
    \alternative {
      { \moveNoteB g,8 g'16 fs  g a b c | }
      { \moveNoteB g8 d g,4 | \fermataUnderBarline }
    }
  }
}

forceBreaks = {
  s2 * 6 \break
  s2 * 5 \break
  s2 * 6 \break
  s2 * 6 \break
  s2 * 5 \break
}

varTwoNotes =
\score {
  \header {
    piece = \markup \large \bold "VARIATIO 2 a 1 Clav."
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

varTwoMidi =
\book {
  \bookOutputName "variation-02-bwv-988"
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
