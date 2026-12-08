%...+....1....+....2....+....3....+....4....+....5....+....6....+....7....+....

\version "2.24.0"
\language "english"

\include "global-variables.ily"

global = {
  \time 12/16
  \key g \major
}

rightHand = \relative {
  \global
  \repeat volta 2 {
    b'16 a g  fs e d  cs8.[~ cs8 e16] |
    a16 g fs  e d cs  b8.[~ b8 a'16] |
    g16 fs e  d cs b  a8[ cs16 e8 g16] |
    fs16 e d  \clef bass cs b a  g fs e  d e c! |
    b16 d g  b d g  d b g  f e d |
    cs16 e g  bf e g  e bf a  g fs! e |
    d16 g b!  \clef treble d g b  a fs d  c b a |
    g16 b d  g b d  g8 d16  b8 fs16 |
    
    \barNumberCheck 9
    g8.[~ g8 b16]  e d cs  b a g |
    fs8.[~ fs8 e'16]  d cs b  a g fs |
    e8.~ e16 fs g  cs, b' a  g a b |
    e,16 d' cs  b cs d  cs e fs  g fs e |
    d4.~\downprall d8 fs,16  a8 d16 |
    d4.~\upprall d8 gs,16  b8 d16 |
    d4.~\upprall d16 e g  cs, e g |
    fs8.~ fs16 d a  fs d fs  a cs d |
  }
  \repeat volta 2 {
    \barNumberCheck 17
    r4. a'16 g fs  e d c |
    b a g  r8.  d''16 c b  a g f |
    e16 d c  b a g  fs!8 ds'16 e8 as,16 |
    b8 ds,16  fs8 a16  c!16 b a  g a fs |
    e16 g b  e g b  g e b  g fs e |
    f16 a c  f a c  a f c  a g fs |
    g16 b e  g e c'!  b a g  fs e ds |
    e16 g e  b g fs  g e g  b e ds |
    
    \barNumberCheck 25
    e16 d! c  b a g  fs8.~[ fs8 a16] |
    d16 c b  a g fs  e8.~[ e8 d'16] |
    c16 b a  g fs e  fs e d  cs d e |
    fs16 e d  \clef bass c! b a  b a g  fs g a |
    b16 a g  f e d  e d c  b c d |
    e16 c e  g c e  c a c  \clef treble e a c |
    fs,16 d fs  a d fs  d a d  fs a c |
    b g d  b g fs  g b d  g8. | \fermataOverBarline
  }
}

leftHand = \relative {
  \global
  \clef bass
  \repeat volta 2 {
    g8.[~ g8 b16]  e d cs  b a g |
    fs8.[~ fs8 e'16]  d cs b a g fs |
    e8[ g16 b8 d16]  cs b a  g fs e |
    d16 e fs  g a b  \clef treble cs d e  fs g a |
    g4.~\prallprall g8 b,16  d8 g16 |
    g4.~\upprall g8 cs,16  e8 g16 |
    g4.~\upprall g16 a c  fs, a c |
    b8.~ b16 g d  b g b  d g a |
    
    \barNumberCheck 9
    b16 a g  fs e d  cs8.[~ cs8 e16] |
    a16 g fs  e d cs  b8.[~ b8 a'16] |
    g16 fs e  d cs b  e d cs  \clef bass b a g |
    cs16 b a  g fs e  a g fs  e fs g |
    fs16 a d  \clef treble fs a d  a fs d  c! b a |
    gs16 b d  f b d  b f e  d cs b |
    a16 d fs!  a d fs  e cs a  g fs e |
    d \clef bass a fs  d a fs  d fs a  d8. |
  }
  \repeat volta 2 {
    \barNumberCheck 17
    d16 e fs  g a b  c! d, c'~  c b a |
    g a b  \clef treble c d e  f g, f'~  f e d |
    c8.~ c16 e g  c b a  g fs! e |
    \clef bass ds16 cs b  a g fs  e ds cs  b c a |
    g8.~ g16 b e  g b ds  e8 g,,16 |
    a8.~ a16 c f  a c ds  e8 as,,16 |
    b8.~ b16 cs ds  e fs g  a g fs |
    g e g  b e ds  e g e  b g b |
    
    \barNumberCheck 25
    c,8.~[ c8 \clef treble e'16]  a g fs  e d c |
    b8.~[ b8 a'16]  g16 fs e d c b |
    a8.~ a16 b c  d e fs  g fs e |
    d8.~ d16 e fs  g a b  c b a |
    g8.~ g16 a b  c d e  f e d |
    c8.~ c16 e d  a e c  a c e |
    a16 c a  fs d a  \clef bass fs d fs a c fs, |
    g b d  \clef treble g b d  g d b  g8. | \fermataUnderBarline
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

varElevenNotes =
\score {
  \header {
    piece = \markup \large \bold "VARIATIO 11 a 2 Clav."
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

varElevenMidi =
\book {
  \bookOutputName "variation-11-bwv-988"
  \score {
    \keepWithTag midi
    \articulate <<
      \new Staff = "upper" << \rightHand >>
      \new Staff = "lower" << \leftHand >>
    >>
    \midi {
      \tempo 8. = 126
    }
  }
}
