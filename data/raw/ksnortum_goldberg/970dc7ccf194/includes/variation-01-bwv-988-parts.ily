%...+....1....+....2....+....3....+....4....+....5....+....6....+....7....+....

\version "2.24.0"
\language "english"

\include "global-variables.ily"

global = {
  \time 3/4
  \key g \major
}

rightHand = \relative {
  \global
  \repeat volta 2 {
    g'16 fs g8~  g16 d e fs  g a b cs |
    d16 cs d8~  d16 a b cs  d e fs d |
    g16 fs g8~  g16 fs e d  cs e a, g |
    fs16 e d cs  d fs \voiceDown a, g  fs a d,8 |
    \staffUp \oneVoice r8 d''16[ c! d8 g, b, d'] |
    r8 e16[ d e8 a, c, e'] |
    r fs16[ e fs8 d a' c,]~ |
    c8 b  r16 g b d  g d g a |
    
    \barNumberCheck 9
    b16 g d b  g b d g  b g fs e |
    a16 e cs a  fs a cs e  a fs e d |
    g16 d b g  e g b d  g fs e d |
    cs g e cs  a cs e g  cs e d cs |
    d8 \clef bass fs,, fs \clef treble a' d fs |
    b,8 \clef bass g, g \clef treble b' e g |
    cs,16 e a, g  fs a d fs  g e d cs |
    fs16 d cs b  a g fs e  d4 |
  }
  \repeat volta 2 {
    \barNumberCheck 17
    fs'16 g a8~  a16 b a g  fs e d c |
    b16 c d8~  d16 e d c  b a g fs |
    e16 gs a b  a e a b  c a ds e |
    fs16 e ds cs  b2~ |
    \voiceOne b16 ds e8~  e16 ds, e8~ \voiceFour e16 \voiceDown ds, e8 |
    \staffUp \oneVoice r16 \voiceOne gs'' a8~  a16 gs,  a8~  a16 gs, a8~ |
    a16 b c fs  b, ds e g  fs e ds a' |
    g16 fs e ds \voiceFour e g \voiceDown b, a  g b e,8 |
    
    \barNumberCheck 25
    \staffUp \oneVoice r8 e'' c e a a, |
    r8 d b d g g, |
    c16 a e c  a c e a  c a c e |
    fs16 c a fs  d fs a c  fs c fs a |
    b16 g d b  g b d g  b f b d |
    e,16 d' c e,  d c' b d,  c e fs! g |
    a16 c, b a  b d b g  c a g fs |
    b16 g fs e  d c b a  g4 | \fermataOverBarline
  }
}

leftHand = \relative {
  \global
  \clef bass 
  \repeat volta 2 {
    g,8[ b'16 a b8 g g, g'] |
    fs,8[ fs'16 e fs8 d fs, d'] |
    e,8[ e'16 d e8 g a, cs'] |
    \voiceTwo d,8[ fs16 e fs8 d] d, r16 c'! |
    \oneVoice b16 a b8~  b16 d e fs  g a b g |
    c,16 b c8~  c16 e fs g  a b c a |
    d,16 cs d8~  d16 a' b c!  d e fs d |
    g16 fs g d  b d g, b  d, g b, d |
    
    \barNumberCheck 9
    g,8 g' b g g, g' |
    fs,8 fs' a fs fs, fs' |
    e,8 e' g e e, g' |
    a,8 e' g e a, g' |
    fs16 a d fs  a fs d a  fs a d, fs |
    g16 b d g  b g d b  g b e, g |
    a8 cs  d16 a fs d  a'8 a, |
    d,16 d' e fs  g a b cs  d4 |
  }
  \repeat volta 2 {
    \barNumberCheck 17
    d,,8[ fs'16 e fs8 d d, fs'] |
    g,8[ b'16 a b8 g g, b'] |
    c,8[ c'16 b c8 fs, a c] |
    a8 fs  ds16 b ds fs  \voiceThree b ds \voiceUp fs a |
    g8. fs16  g8. \voiceDown fs,16 \voiceTwo g8. b,16 |
    \voiceThree c8. \voiceUp b''16  c8. \voiceDown b,16 \oneVoice c8. e,16 |
    ds8 a' g as, b fs' |
    \voiceTwo e8[ g16 fs g8 e]  e, r16 d'! |
    
    \barNumberCheck 25
    \oneVoice c16 e a c  e c a e  \stemDown c e d c |
    \stemNeutral b16 d g b  d b g d  b d c b |
    a8 c e g fs e |
    d8 fs a c b a |
    g8 b d f e d |
    c8 e fs! gs a g |
    fs8 d g g, d' d, |
    g16 g, a b  c d e fs  g4 | \fermataUnderBarline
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

varOneNotes =
\score {
  \header {
    piece = \markup \large \bold "VARIATIO 1 a 1 Clav."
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

varOneMidi =
\book {
  \bookOutputName "variation-01-bwv-988"
  \score {
    \keepWithTag midi
    \articulate <<
      \new Staff = "upper" << \rightHand >>
      \new Staff = "lower" << \leftHand >>
    >>
    \midi {
      \tempo 4 = 104
    }
  }
}
