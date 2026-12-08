%...+....1....+....2....+....3....+....4....+....5....+....6....+....7....+....

\version "2.24.0"
\language "english"

%%% Positions and shapes %%%

beamPositionsA = \once \override Beam.positions = #'(-3.5 . -3)

%%% Music %%%

\include "global-variables.ily"

global = {
  \time 3/4
  \key g \major
}

rightHand = \relative {
  \global
  \repeat volta 2 {
    d'16 g b a  g b d c  b d g r |
    d,16 fs a g  fs a c b  a d fs r |
    b,,16 d g fs  e g b a  g cs e r |
    a,,16 d fs e  d fs a g  fs a d8~ |
    d16 b g a  b g d e  f d b r |
    e'16 c a b  c a e fs!  g e c r |
    a''16 fs d e  fs d a b  c a fs c' |
    b16 g d fs  g d b c  d b g a |
    
    \barNumberCheck 9
    b8 b''16 a  g fs e d  cs e d e |
    a,8 a'16 g  fs e d cs  b d cs d |
    g,8 g'16 fs  e d cs b  a cs b d |
    cs16 e a, b  cs a e fs  g e cs e |
    d8 fs a d  r16 c! a fs |
    g8 b d[ g]  r16 g fs g |
    a,8 cs e g  r16 g a cs, |
    d fs a cs  d cs32 b a g fs e  d4 |
  }
  \repeat volta 2 {
    \barNumberCheck 17
    a16 d fs e  d fs a g  fs a c! r |
    d,,16 g b a  g b d c  b d f r |
    e16 c a b  c a fs! g  a fs ds e |
    fs16 ds b cs \clef bass ds b fs g  a fs ds fs |
    g16 b e ds  \clef treble e g b a  g b e r |
    e,16 a c b a c e d  c e a r |
    r16 c, b fs'  g ds e g,  fs e' ds a' |
    g16\prall fs e8  r16 a, g fs  \appoggiatura { fs8 } e4~ |
    
    \barNumberCheck 25
    e8 e'16 d  c b a g  fs! as cs e |
    d16 fs, d' c!  b a gs fs  e gs b d |
    c16 e, c' b  a c e d  c e a g |
    fs16 a c b a g fs e  d fs a c |
    b16 d g, a b g d e f d b d  |
    e16 g  c, d e c a b  c a e g |
    fs16 a d, e  fs d a b  c a fs a |
    b16 d g, a  b g b d  g4 | \fermataOverBarline
  }
}

leftHand = \relative {
  \global
  \clef bass
  \repeat volta 2 {
    g8 d b g  r16 g' fs e |
    fs8 d a fs  r16 fs' e d |
    e8 b g[ e]  r16 e' d cs |
    d8 a fs d  r16 c'! b a |
    b8 d g[ b]  r16 g f g |
    \beamPositionsA c,8 e a[ c]  r16 a g a |
    d,8 fs a[ d]  r16 d, c d |
    g,8 g' b,[ d] g, r |
    
    \barNumberCheck 9
    \clef treble g'16 b d c  b d g fs  e g b r |
    fs,16 a cs b  a cs fs e  d fs a r |
    \clef bass e,16 g b a  g b e d \clef treble cs e g fs |
    e16 g cs b  a cs e d  cs e a g |
    fs16 a d, e  fs d a b  c! a fs a |
    b16 d g, a  b g e fs  g e b d |
    \clef bass cs16 e a, b  cs a e fs  g e cs e |
    fs16 a d, e  fs d fs a  d4 |
  }
  \repeat volta 2 {
    \barNumberCheck 17
    d8 a fs d  r16 c'! b a |
    g8 d b[ g]  r16 f' e d |
    c16 e a g  fs! a c b  a c ds cs |
    \clef treble b ds fs e  ds fs a g  fs a c! a |
    b16 g e fs  g e b ds \clef bass e b g b |
    c16 a e gs  a e c d  e c a c |
    ds,8 ds' e c a b |
    e,8 g b e  r16 d c b |
    
    \barNumberCheck 25
    c16 e g f  e g c b  as cs fs! r |
    b,,16 d fs e  d fs b a  gs b e r |
    a,,16 c e d  c a c e  a c fs, g |
    a16 fs d e  fs d a b  c a fs d |
    g8 b d f  r16 f e d |
    c8 e g c  r16 c b c |
    d,8 fs a c  r16 c d fs, |
    g16 b d fs  g fs32 e d c b a  g4 | \fermataUnderBarline
  }
}

forceBreaks = {
  % page 1
  s2. * 3 \break
  s2. * 3 \break
  s2. * 3 \break
  s2. * 3 \break
  s2. * 4 \pageBreak
  
  % page 2
  s2. * 3 \break
  s2. * 3 \break
  s2. * 3 \break
  s2. * 3 \break
}

varEightNotes =
\score {
  \header {
    piece = \markup \large \bold "VARIATIO 8 a 2 Clav."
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

varEightMidi =
\book {
  \bookOutputName "variation-08-bwv-988"
  \score {
    \keepWithTag midi
    \articulate <<
      \new Staff = "upper" << \rightHand >>
      \new Staff = "lower" << \leftHand >>
    >>
    \midi {
      \tempo 4 = 100
    }
  }
}
