%...+....1....+....2....+....3....+....4....+....5....+....6....+....7....+....

\version "2.24.0"
\language "english"

\include "global-variables.ily"

%%% Positions and shapes %%%

moveOrnamentA = \offset Y-offset 0.25 \etc

beamPositionsA = \once \override Beam.positions = #'(3.5 . 4.5)
beamPositionsB = \once \override Beam.positions = #'(3.5 . 4.5)
beamPositionsC = \once \override Beam.positions = #'(3.5 . 4.5)

%%% Music %%%

global = {
  \time 3/4
  \key g \major
}

rightHand = \relative {
  \global
  \repeat volta 2 {
    b'16 d fs a  g8. c,16  b a g b |
    a16 cs e g  fs8. b,16  a g fs a |
    g16 b d fs  e8. a,16  g fs e g |
    fs16 e fs e  \beamPositionsA fs a d cs  d fs a c, |
    b16 g' a, fs'  g, e' f, d'  e, c' d, b' |
    c16 e, b' d,  a' c, g' b,  fs'! a, e' g, |
    \clef bass a fs' g, e'  fs, d' e, c'  d, b' c, a' |
    b,16 a b a  b d g fs  g8 r |
    
    \barNumberCheck 9
    \clef treble d''16 b' c, a'  b, g' a, fs'  g, e' fs, d' |
    e,16 d' cs b  cs e a8  a\mordent r |
    b,16 g' a, fs'  g, e' fs, d'  e, cs' d, b' |
    cs,16 b' a gs  a cs e8 e4~\mordent |
    e16 d e cs  d b c a  b g a fs |
    g16 e' fs, d'  e, cs' \grace { d32 } cs16( b)  \grace { cs32 } b16 a b g' |
    g8. fs32 e  fs16 d b g  a fs g e' |
    fs,16 e fs e  \beamPositionsC fs a d cs  d8 r |
  }
  \repeat volta 2 {
    \barNumberCheck 17
    a'16 fs g e  fs d e c!  d b c a |
    b16 g a fs  g e fs ds  e c d b |
    \clef bass c16 a b gs  a fs g e  f ds e cs |
    ds16 cs ds cs  ds4~ ds16 fs b a |
    \clef treble g16 b a c  b ds cs e  ds fs e g |
    fs16 a g b  a c b d  c e ds fs |
    e16 g fs a  g b a c!  b g a fs |
    g16 e fs ds  e c b a  g fs e8~ |
    
    \barNumberCheck 25
    e16 e' b d  c b a c  b d c e |
    d16 b a c  b a gs b  a c b d |
    c a g! b  a fs' g e  fs d e c' |
    c8~ c32 b a g  fs16 g a fs  \grace { e8 } d4~ |
    d16 b c a  b g' a, f' g, e' f, d' |
    e,8 r32 g a b  c16 a b g  a fs! g e |
    fs16 e' d8~  d32 e fs g fs e d c  b16 g' a, fs' |
    g,16 fs g fs  g b d fs  g8 r | \fermataOverBarline
  }
}

leftHand = \relative {
  \global
  \clef bass
  \repeat volta 2 {
    g,16 b a c  b d c e  d fs e g |
    fs16 a g b  a \clef treble cs b d  cs e d fs |
    e16 g fs a  g b a cs  b d cs e |
    d16 cs d cs  d2~ |
    d16 b c a  b g a f  g e f d |
    \clef bass e16 c d b  c a b g  a fs! g e |
    fs16 d e c  d b c a  b g a fs |
    g16 fs g fs  g4~ \beamPositionsB g16 d' g fs | 
    
    \barNumberCheck 9
    \clef treble g16 b d fs  g8. a16  b cs d b |
    cs16 b a g  fs e ds cs  \clef bass b a g fs |
    e16 g b ds  \clef treble e8. fs16  g a b g |
    a16 d, cs b  cs e a b  cs e g b, |
    a16 fs' g, e'  fs, d' e, c'!  d, b' c, a' |
    \clef bass b,16 g' a, fs' g, e' fs, d'  e, cs' d, b' |
    cs,16 a' b, g'  a, fs' g, e'  fs, d' e, cs' |
    d16 cs d cs  d a fs a  d,8 r |
  }
  \repeat volta 2 {
    \barNumberCheck 17
    d16 fs a cs  d8. e16  fs g a fs |
    g16 b, c d  g,8. fs'16 g a b gs |
    a16 c, d e  a,8. gs'16  a b cs as |
    b16 as b as  b fs g a b,8 \clef treble ds'\moveOrnamentA \turn |
    e16 g fs a  g fs e g  fs ds e cs |
    \clef bass ds16 cs b d  c a b gs  a g fs a |
    g16 e fs ds  e ds cs e  ds e fs ds |
    e16 g, a b  e, fs g a  b c d b |
    
    \barNumberCheck 25
    c16 e d f  e g fs a  gs b a c |
    \clef treble b16 d c e  d f e gs  fs a gs b |
    a16 c b d  c a b g  a fs g e |
    fs16 d e cs  d b' c, a'  b, g' a, fs' |
    b,8 r32 d e fs  g16 e f d  e c d b |
    \clef bass g16 e f d  e c' d, b'  c, a' b, g' |
    a,16 g' fs c  b d g b  d b c a |
    b16 a b a  b g d b  g8 r | \fermataUnderBarline
  }
}

forceBreaks = {
  % page 1
  s2. * 3 \break
  s2. * 4 \break
  s2. * 3 \break
  s2. * 3 \break
  s2. * 3 \pageBreak
  
  % page 2
  s2. * 3 \break
  s2. * 3 \break
  s2. * 3 \break
  s2. * 3 \break
}

varSeventeenNotes =
\score {
  \header {
    piece = \markup \large \bold "VARIATIO 17 a 2 Clav."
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

varSeventeenMidi =
\book {
  \bookOutputName "variation-17-bwv-988"
  \score {
    \keepWithTag midi
    \articulate <<
      \new Staff = "upper" << \rightHand >>
      \new Staff = "lower" << \leftHand >>
    >>
    \midi {
      \tempo 4 = 120
    }
  }
}
