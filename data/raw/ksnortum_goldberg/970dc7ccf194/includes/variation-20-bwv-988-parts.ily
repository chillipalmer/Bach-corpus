%...+....1....+....2....+....3....+....4....+....5....+....6....+....7....+....

\version "2.24.0"
\language "english"

\include "global-variables.ily"
\include "force-initial-clef.ily"

global = {
  \time 3/4
  \key g \major
}

rightHand = \relative {
  \global
  \repeat volta 2 {
    r16 b' r g r d r b \clef bass r g fs e |
    fs8 a \clef treble d fs a d |
    r16 g, r e r cs r a \clef bass r g fs e |
    d8 fs a d \clef treble fs a |
    r16 g r d r b r g \clef bass r f e d |
    c8 e g c e g |
    r16 fs r d r a r fs r d c d |
    g,8 b d g fs c' |
    
    \barNumberCheck 9
    \beamEighthNotes.34
    \tuplet 3/2 8 { b16 a b  c b c } \tupletOff \tuplet 3/2 { 
      \clef treble d c d  e d e  fs e fs  g fs g |
      a16 g a  b a b  cs b cs  d cs d  e d e  fs e fs |
    }
    g8 r \clef bass e,,4\mordent r8 \clef treble b'' |
    g'8 r \clef bass cs,,,4\mordent r8 \clef treble g''' |
    \tuplet 3/2 { 
      fs16 a d,  e g cs,  d fs b,  c e a,  b d g,  a c fs, |
    }
    g8[ \clef bass g, fs a d, d'] |
    \tuplet 3/2 { \clef treble cs16 a b  cs d e } fs8[~ 
      \tuplet 3/2 { fs16 e d] } b'8[ cs]\turn |
    \tuplet 3/2 { d16 a fs \clef bass d a fs } d8 r r4 |
  }
  \repeat volta 2 {
    \barNumberCheck 17
    \clef treble r16 a''' r fs r d r a r fs r d |
    \clef bass r16 b r g r d r b r g[ a b] |
    c8[ g' c e a, \clef treble c']~ |
    \tupletOn
    \tuplet 3/2 { c16 b as } \tupletOff \tuplet 3/2 { 
      b cs ds  e ds cs  ds e fs  g fs e  fs g a |
      b16 a g  a b c!
    } ds,8[ c'] b[ d,]~ |
    \tuplet 3/2 { d16 cs ds  e fs g } as,8[ g'] fs[ a,] |
    g8[ ds] \clef bass e[ c] ds,[ \clef treble ds''] |
    e8[ e,] \tuplet 3/2 { 
      r16 g b  e g ds  e b g  r gs f' | 
      
      \barNumberCheck 25
      e16 c a  r d, b'  r c, a'  r b, g'  r c, a'  r fs ef' |
      d16 b g  r c, a'  r b, g'  r a, fs'  r b, g'  r e d' |
      c16[ a e
    } c8]-. c[-. c-. c-. c'] |
    \tuplet 3/2 { c16[ a fs } d8]-.  d[-. d-. d-. c'] |
    \tuplet 3/2 { b16 g d'  c a e' } d8[ b, g f''] |
    \tuplet 3/2 { 
      e16 g c,  d f b,  c e a,  b d g,  a c fs,!  g b e, |
      fs16 d e  fs g a
    } b,8[~ \tuplet 3/2 { b16 a g] } e'8[ fs]\turn |
    \tuplet 3/2 { g16 d b \clef bass g d b } g8 r r4 | \fermataOverBarline
  }
}

leftHand = \relative {
  \global
  \clef bass
  \bassToTreble
  \repeat volta 2 {
    g8 b d g b cs |
    r16 d r a r fs r d r \clef bass a g fs |
    e8 g a cs e g |
    r16 fs r d r a r fs r e d c |
    b8 d g b d f |
    r16 e r c r g r e r c b a |
    d8 fs a \clef treble d fs a |
    r16 b r g r d r b r a g fs |
    
    \barNumberCheck 9
    g8 r b''4\mordent r8 e,, |
    a,8 r a''4\mordent r8 d,, |
    \beamEighthNotes.34
    \tupletOff
    \tuplet 3/2 { 
      b'16 c b  a b a  g a g  fs g fs  e fs e  d e d |
      \clef bass cs16 d cs  b cs b  a b a  g a g  fs g fs  e fs e |
    }
    d8[ a' fs' a, d, c'] |
    \tuplet 3/2 { 
      \clef treble b16 g d'  cs a e'  d b fs'  e cs g'  fs d a'  g e b' |
    }
    \stemDown a8[~ \tuplet 3/2 { a16 b cs]  d[ cs b } a8]~ 
      \tuplet 3/2 { \stemNeutral a16 g fs  e fs g } |
    fs8 r \tuplet 3/2 { r16 fs a  d fs a } d8 r |
  }
  \repeat volta 2 {
    \barNumberCheck 17
    \clef bass d,,,8[ d, fs a d fs] |
    g8[ \clef treble  b d g] b4~\mordent |
    \tupletOn
    \tuplet 3/2 8 { b16 e,ds  e fs g } \tupletOff \tuplet 3/2 { 
      a g fs  g a b  c b a  g fs e |
    }
    ds8[~ \tuplet 3/2 { ds16 e fs]  g fs e  fs g a } \clef bass b,8[ a] |
    \tuplet 3/2 { g16 fs e~  e ds e  f e f  fs e fs  g fs g  gs fs gs | }
    a8[~ \tuplet 3/2 { 
      a16 as b]  c b c  cs b cs  d cs d  ds cs ds | 
      \clef treble e16 ds e  fs e fs  g fs g  a g a  b a b  c b a |
      g16 fs g  a g fs
    } e4. \clef bass d,!8 |
    
    \barNumberCheck 25
    c8[ e'-. e-. e-. e-. c,] |
    b8[ d'-. d-. d-. d-. b,] |
    a8 \tuplet 3/2 { r16 b' g'  r a, fs'  r g, e'  r fs, d'  r g, e' } |
    d,8 \tuplet 3/2 { 
      \clef treble r16 a' fs'  r b, g'  r c, a'  r b, g'  r a, fs' |
    }
    g,8[ g']~ \tuplet 3/2 { 
      g16 b e,  f a d,  e g c,  d f b, |
      c16 g e'  d b f'
    } e8[ g' c e,] |
    d8[~ \tuplet 3/2 { d16 e fs]  g[ fs e } d8]~
      \tuplet 3/2 { d16 c b  a b c } |
    b8 r \tuplet 3/2 { r16 b, d  g b d } g8 r | \fermataUnderBarline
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
  s2. * 2 \break
  s2. * 2 \break
  s2. * 3 \break
  s2. * 3 \break
}

varTwentyNotes =
\score {
  \header {
    piece = \markup \large \bold "VARIATIO 20 a 2 Clav."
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

varTwentyMidi =
\book {
  \bookOutputName "variation-20-bwv-988"
  \score {
    \keepWithTag midi
    \articulate <<
      \new Staff = "upper" << \rightHand >>
      \new Staff = "lower" << \leftHand >>
    >>
    \midi {
      \tempo 4 = 96
    }
  }
}
