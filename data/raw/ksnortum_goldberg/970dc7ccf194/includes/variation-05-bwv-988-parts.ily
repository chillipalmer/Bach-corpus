%...+....1....+....2....+....3....+....4....+....5....+....6....+....7....+....

\version "2.24.0"
\language "english"

\include "global-variables.ily"

%%% Positions and shapes %%%

moveClefA = \once \override Staff.Clef.X-extent = #'(0 . 1.5)
moveClefB = \once \override Staff.Clef.X-extent = #'(0 . 1.75)

%%% Music %%%

global = {
  \time 3/4
  \key g \major
}

rightHand = \relative {
  \global
  \repeat volta 2 {
    r16 d' e fs  g fs g a  b a g b |
    a16 g fs e  d e fs g  a fs e d |
    g16 fs e d  cs d e fs  g b a g |
    fs16 e d cs  d a d e  fs d fs a |
    d16 b a b  g b a b  d, g fs g |
    e16 g d g  c, g' b, g'  a, g' b, g' |
    c,16 g' b, g'  c, fs e fs  d fs c fs |
    b,16 g' fs e  d c b a  g8 r |
    
    \barNumberCheck 9
    b''8 r g, r b'4 |
    a8 r fs, r a'4 |
    g16 fs e ds  e g d g  cs, g' b, g' |
    cs,16 g' e g  a,8 g' fs g\turn |
    a8 e, fs fs' g a |
    b8 fs, e g' a b |
    e,8 g, \clef bass a, e' cs a |
    d,8 \clef treble d' fs[ a]  d4 |
  }
  \repeat volta 2 {
    \barNumberCheck 17
    fs8 r d, r fs'4\downmordent |
    g8 d16 g  a8 d,16 a'  b8( g) |
    e8[( c])  a[( g'])  fs32 e ds16 e8~ |
    e8 ds\prall r \clef bass a, g\prall fs |
    e8 r \clef treble e'' r \clef bass d,,4\downmordent |
    c8 r \clef treble  e'' r \clef bass a,,,4\prallmordent |
    b8 r \clef treble g''' fs e ds |
    e8 r \clef bass e,,4~  e16 d! c b |
    
    \barNumberCheck 25
    c16 e d e  a e d e  c' a g a |
    fs'16 a, g a \clef treble g' d c d  b' g fs g |
    e'16 d c d  fs d c d  g d c d |
    a'16 d, c b  c b a g  fs a' g fs |
    g8 b, r \clef bass f, e d |
    c16 c' b c \clef treble d c e c  fs c g' c, |
    a'16 c, b a  b8[ d'] \moveClefA \clef bass d,, \clef treble c'' |
    b16 g d g  b g d' b  g'4 | \fermataOverBarline
  }
}

leftHand = \relative {
  \global
  \clef bass
  \repeat volta 2 {
    g8 r \clef treble b' r \clef bass g,4 |
    fs8 r \clef treble a' r \clef bass fs,4 |
    e8 r \clef treble g' r \clef bass e,4 |
    d8 r \clef treble fs' r \clef bass d, c! |
    b8 r \clef treble d'' r \clef bass b,,4 |
    c8 r \clef treble e'' r \clef bass c,,4 |
    d8 r \clef treble a'' r \clef bass d,,4 |
    g,8 r \clef treble b''4~  b16 a g fs |
    
    \barNumberCheck 9
    g16 b cs d  e fs e d  cs b a g |
    fs16 a b cs  d e d cs  b a g fs |
    e8 fs g b  e4~\mordent |
    e8 d  cs16 e b e  a, e' g, e' |
    fs,16 e' d cs  d a d, d'  e, d' fs, d' |
    g,16 e' d cs  d b e, d'  fs, d' g, d' |
    a16 d cs b  cs e a, cs  e, g fs e |
    fs16 a d, fs \clef bass a, d fs, a  d,4 |
  }
  \repeat volta 2 {
    \barNumberCheck 17
    r16 \clef treble d'' c b  a g fs e  d c' b a |
    b16 g fs e  d c b a  g g' a b |
    c16 d e d  c b a g  a b c a |
    b16 a b fs  b, cs ds e  fs g a fs |
    g b g e  g b g e  g b g e |
    a16 c a e  g c g e  fs c' fs, e |
    g16 b g e  b b' a b  g b fs b |
    g16 e g b  e b g b  e,8 r |
    
    \barNumberCheck 25
    \clef bass e8 r c, r e'4 |
    d8 r b, r d'4 |
    c8 b a g fs e |
    fs8 g16 a  d,4~  d16 c' b a |
    b16 g fs g  a g b g  c g d' g, |
    e'8 g, r b a g |
    fs16 \clef treble d' e fs  g d b g  a c g' fs |
    g8 \moveClefB \clef bass g, d b  g4 | \fermataUnderBarline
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

varFiveNotes =
\score {
  \header {
    piece = \markup \large \bold "VARIATIO 5 a 1 ovvero 2 Clav."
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

varFiveMidi =
\book {
  \bookOutputName "variation-05-bwv-988"
  \score {
    \keepWithTag midi
    \articulate <<
      \new Staff = "upper" << \rightHand >>
      \new Staff = "lower" << \leftHand >>
    >>
    \midi {
      \tempo 4 = 132
    }
  }
}
