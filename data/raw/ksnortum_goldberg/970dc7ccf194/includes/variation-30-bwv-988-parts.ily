%...+....1....+....2....+....3....+....4....+....5....+....6....+....7....+....

\version "2.24.0"
\language "english"

\include "global-variables.ily"

%%% Positions and shapes %%%

forceHShiftA = \once \override NoteColumn.force-hshift = 1.1
forceHShiftB = \once \override NoteColumn.force-hshift = 0.6
forceHShiftC = \once \override NoteColumn.force-hshift = 0

beamPositionsA = \once \override Beam.positions = #'(-3.6 . -4.1)

%%% Music %%%

global = {
  \time 4/4
  \key g \major
}

rightHandUpper = \relative {
  \repeat volta 2 {
    \voiceOne 
    \partial 8 s8 |
    s1 * 4 |
    \voiceFive r2 a''4\rest b8\rest d, |
    g8 fs e d  cs\prall b16 cs  a8 r |
    a'4 a b b |
    a8 b a g  fs e d\noBeam 
  }
  \repeat volta 2 {
    \partial 8 \voiceOne a'8 |
    fs8 a fs a  d, e16 fs  g8 e |
    a8 g fs e  ds\prall cs16 ds  b8 b' |
    e,8 b' e, b'  ds,16 e fs g  a8 g16 fs |
    g8 fs16 e  ds e fs ds  e2~ |
    e16( d) fs( e)  g( fs) a8  d,4. c16 d |
    e8 fs16 g  a8 g  fs16\prall e32 fs d8  r4 |
    b'8 c d b  c b a g |
    fs8 g a fs  g4 g8 
  } \fermataOverBarline
}

rightHandMiddle = \relative {
  \repeat volta 2 {
    \voiceOne 
    \partial 8 d''8\rest |
    d2\rest d4\rest d8\rest d, |
    g8 a b c  d c16 b  a8 r |
    d4 d e e |
    d8 e d c  b\prall a g4 |
    g8 a b c  d c16 b \voiceFour a8 d~ |
    d8 c b4  a4. b16 cs |
    d8 e fs d  b d g fs |
    e8. d16~  d cs e8~  \forceHShiftA e16 d8 cs16 \forceHShiftC d8
  }
  \repeat volta 2 {
    \partial 8 s8 |
    s1 * 7 |
    s2. s8
  }
}

rightHandLower = \relative {
  \repeat volta 2 {
    \voiceFour 
    \partial 8 r8 |
    R1 |
    g'4 g a a |
    g8 a g f  e d c b' |
    a8 g a fs!  g4 g8 d |
    g4 g a \voiceOne a |
    s1 * 2 |
    s4. \voiceTwo a8~ \beamPositionsA a g \forceHShiftB fs\noBeam
  }
  \repeat volta 2 {
    \partial 8 \voiceFour r8 |
    a4 a b b |
    a8 b a g  fs e ds\noBeam r |
    b'4 b c c |
    b8 c b a  g fs16 g e8 r |
    r2 g4 g |
    c8. d16 c8 b  a b c d |
    b8 a16 b g8 r  r e'16 d c8 e | 
    a,16 d c! b  c a d8~  d c16 d b8
  }
}

rightHand = {
  \global
  <<
    \new Voice \rightHandUpper
    \new Voice \rightHandMiddle
    \new Voice \rightHandLower
  >>
}

leftHandUpper = \relative {
  \repeat volta 2 {
    \voiceThree 
    \partial 8 d8 |
    g8 a b c  d c16 b  a8 g16 a |
    b8 a g2  fs8\prall e16 fs |
    g4 r8 d'  c b a g |
    fs!4~\prallprall fs16 e32 fs d8~  d4 r |
    s1 |
    \staffUp \voiceTwo g'8 a g fs  e \voiceDown d cs\noBeam r |
    fs,8 g a fs  g fs e d |
    cs8 d e cs  d4 d8\noBeam
  }
  \repeat volta 2 {
    \partial 8 \clef treble fs'8 |
    d8 fs d fs  g d d g |
    e8 r r4 fs fs |
    g4 g  fs8 g fs e |
    ds8 e16 fs \clef bass b,4~  b8 a16 b  g8 a16 b |
    c8 \clef treble d e fs  g fs16 e  d8\noBeam r |
    r8 a'  e d16 e  fs8 g4 fs8 |
    \clef bass d4 d e e |
    d8 e d c  b[ a] g
  }
}

leftHandLower = \relative {
  \repeat volta 2 {
    \voiceTwo 
    \partial 8 r8 |
    g2 fs |
    e2 d4. c8 |
    b2 c |
    d2 g,4  r8 b'16 a |
    g8 fs16 g  e8 d16 e  fs4. b8 |
    e,4. fs16 g  a4~ a16 g fs e |
    fs4 d g g, |
    a2 d,4 r8
  }
  \repeat volta 2 {
    \partial 8 \clef treble r8 |
    d''4 c b g |
    c8 b c a  b4. a8 |
    g8 e' g, e'  a,4. as8 |
    b4 \clef bass b, e4. d!8 |
    c4 \clef treble c' b4. c16 b |
    a4. b16 c  d4. c16 d |
    \clef bass g,8 a b g  c4. cs8 |
    d4 d, g4 g,8
  } \fermataUnderBarline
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
  \partial 8 s8 
  s1 * 3 \break
  s1 * 4 \break
  s1 * 3 \break
  s1 * 3 \break
}

varThirtyNotes =
\score {
  \header {
    piece = \markup \large \bold \column {
      "VARIATIO 30 a 1 Clav."
      "Quodlibet"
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

varThirtyMidi =
\book {
  \bookOutputName "variation-30-bwv-988"
  \score {
    \keepWithTag midi
    \articulate <<
      \new Staff = "upper" << \rightHand >>
      \new Staff = "lower" << \leftHand >>
    >>
    \midi {
      \tempo 4 = 66
    }
  }
}
