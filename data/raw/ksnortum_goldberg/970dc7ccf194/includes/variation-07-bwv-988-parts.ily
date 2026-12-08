%...+....1....+....2....+....3....+....4....+....5....+....6....+....7....+....

\version "2.24.0"
\language "english"

\include "global-variables.ily"

global = {
  \time 6/8
  \key g \major
}

rightHand = \relative {
  \global
  \tempo "al tempo di Giga"
  \repeat volta 2 {
    b'8. a16 b8  d,8. g16 b8 |
    a8.\prall g16 a8  d4. |
    g8.\mordent fs16 g8  a,8. e'16 g8 |
    fs8.\prall e16 fs8  d4.~ |
    d4 e32( fs g a  b8.) g16 d8 |
    e4 fs32( g a b  c8.) a16 e8 |
    fs8. d16 g8  a,8. b16 c8 |
    \grace { c8 } b4.~  b8. a16 g fs |
    
    \barNumberCheck 9
    g4 d'8 g4.~\mordent |
    g8 a16 g fs e  fs4.~\mordent |
    fs8. g16 fs8  e8. cs16 d8 |
    cs8.\prall d16 e8  a,4.~ |
    a4 b32( cs d e  fs8.) d16 a8 |
    b4 cs32( d e fs  g8.) e16 b8 |
    \grace { b8 } cs8. a16 a'8  d,8. e16 cs8 |
    \grace { cs8 } d4.~ d |
  }
  \repeat volta 2 {
    \barNumberCheck 17
    fs8. e16 fs8  a,8. d16 fs8 |
    g8. fs16 g8  b4. |
    e,4 fs32( g a b  c16) b a g fs e |
    ds8.\mordent cs16 ds8  b4.~ |
    b8. b'16 fs8  g8. ds16 e8 |
    c!8. e16 gs8  a4 b32( a g fs!) |
    g8. a16 b8  e,8. fs16 ds8 |
    e8. b16 g8  e4 b'8 |
    
    \barNumberCheck 25
    b8. gs16 a8  d8 e16 d c b |
    c8. e16 d8  e8. g16 fs8 |
    g8 a16 g fs e  a8. b16 g8 |
    fs8.\prall e16 fs8 d4.~ |
    d4 e32( fs g a  b8.) g16 d8 |
    e4 fs32( g a b  c8.) a16 e8 |
    fs8. d16 d'8  g,8. a16 fs8 |
    g4.~ g | \fermataOverBarline
  }
}

leftHand = \relative {
  \global
  \clef bass
  \repeat volta 2 {
    g4\mordent g,8 g'4.~\mordent |
    g4. fs8.\prall e16 d8 |
    e4 d'8 cs4 a8 |
    d4.~ d8. e16 c!8 |
    b8. c16 a8  g8. a16 b8 |
    c8. d16 b8  a8. b16 c8 |
    d8. c16 b8  c4 d8 |
    g,8. fs16 g8  d8. a'16 c8 |
    
    \barNumberCheck 9
    b8.\prall a16 b8  e,8. b'16 d8 |
    cs8.\prall b16 a8  d8. cs16 d8 |
    g,8. b16 d8 \clef treble g4.~ |
    g8 a16 g fs e  fs8. g16 a8 |
    \clef bass d,8. a16 fs8  d8. e16 fs8 |
    g8. a16 fs8  e8. fs16 g8 |
    a8. g16 fs8  b8. g16 a8 |
    d,8. fs16 a8  d4. |
  }
  \repeat volta 2 {
    \barNumberCheck 17
    d4 d,8 d'4 c8 |
    b8.\prall a16 b8  g8. a16 b8 |
    c8. d16 b8  a8. b16 c8 |
    b4 b,8 b'8. a16 b8 |
    g4 a32( b cs ds  e8.) b16 g8 |
    a4 b32( c! d! e  f8.) e16 ds8 |
    e4 g,8  c8. a16 b8 |
    e,4.~  e8. e'16 d!8 |
    
    \barNumberCheck 25
    c8.\prall b16 c8  gs8. b16 e,8 |
    a8. c16 b8  c8. b16 a8 |
    b8. e16 d8  cs8.\prall b16 cs8 |
    d4.~  d8. e16 c!8 |
    b8. c16 a8  g8. a16 b8 |
    c8. d16 b8  a8. b16 c8 |
    d8. c16 b8  e8. c16 d8 |
    g,8. d16 b8  g4. | \fermataUnderBarline
  }
}

forceBreaks = {
  s2. * 5 \break
  s2. * 6 \break
  s2. * 5 \break
  s2. * 5 \break
  s2. * 5 \break
}

varSevenNotes =
\score {
  \header {
    piece = \markup \large \bold "VARIATIO 7 a 1 ovvero 2 Clav."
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

varSevenMidi =
\book {
  \bookOutputName "variation-07-bwv-988"
  \score {
    \keepWithTag midi
    \articulate <<
      \new Staff = "upper" << \rightHand >>
      \new Staff = "lower" << \leftHand >>
    >>
    \midi {
      \tempo 4. = 60
    }
  }
}
