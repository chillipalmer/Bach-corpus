%...+....1....+....2....+....3....+....4....+....5....+....6....+....7....+....

\version "2.24.0"
\language "english"

\include "global-variables.ily"
\include "force-initial-clef.ily"

global = {
  \time 3/4
  \key g \major
}

rightHandUpper = \relative {
  \repeat volta 2 {
    r8 g'  b'16 a g fs  e d cs b |
    a16 g fs8  a'16 g fs e  d cs b a |
    g16 fs e8  g'16 fs e d  cs b a g |
    fs16 e d8 r r16 e32 fs  g a b cs d8~ |
    d8 b,16 c!  d e fs g  a b c d |
    e8 c,16 d  e fs g a  b c d e |
    fs8 d,16 e  fs g a b  c d e fs |
    g8 r  r16 fs32 e d c b a  g16 r r8 |
    
    \barNumberCheck 9
    \voiceOne r16 b'[ b] \oneVoice r16  r32 g fs e d16 r  r32 c b a g16 r |
    \voiceOne r16 a'[ a] \oneVoice r16  r32 d, cs b a16 r  r32 g fs e d16 r |
    \voiceOne r16 g'[ g] \oneVoice r16  r32 c,! b a g16 r  r32 a g fs e16 r |
    \voiceOne r16 g'[ g] \oneVoice r16  r32 fs, e d cs16 r  r32 d cs b a16 r |
    r16 a' a' g  fs e d c!  b a g fs |
    b16 g fs e  d c b a  g b e d |
    cs16 b a b  cs d e fs  g a b cs |
    d16 cs32 b a g fs e  d8 r r4 |
  }
  \repeat volta 2 {
    \barNumberCheck 17
    a''8\mordent r16 g  \grace { g } fs8 r16 e  \grace { e16 } d8 r16 c |
    b8\prallprall r16 a  \grace { a } g8 r16 fs  \grace{ fs16 } e8 r16 d |
    c8\prallprall r16 \clef bass b  \grace { b } a8 r16 g  \grace { g } fs8 r16
      e |
    \grace { e16 } ds8 r16 fs  a8 r16 c  b8\prallprall r16 a |
    g8 r \clef treble r16 ds'' e fs  g gs a b |
    c16 a g! f  e d! c b  a g fs! e |
    ds16 c' b8  r32 b cs ds e fs g16~  g fs e\prall ds |
    e32 c b a b r r16  r32 fs e ds e r r16  r32 \clef bass a, g fs g r r16 |
    
    \barNumberCheck 25
    \clef treble \voiceOne r16 e' f g  a b c d  e8 r |
    r16 d c b  a g fs e  d8 r |
    \clef bass r16 d r b r d r b r b r g |
    r16 g r e r g r e r e r c |
    r16 c r a r c r e r g r b |
    r16 d r b r d r fs! r \clef treble a r c |
    r16 cs d e  fs g a b  c!8 r |
    r16 b a g  fs e d c  b8 r | \fermataOverBarline
  }
}

rightHandLower = \relative {
  \repeat volta 2 {
    s2. * 8 |
    
    \barNumberCheck 9
    \voiceFour r16 d''[ d] s s2 |
    r16 d[ d] s s2 |
    r16 b[ b] s s2 |
    r16 a[ a] s s2 |
    s2. * 4 |
  }
  \repeat volta 2 {
    \barNumberCheck 17
    s2. * 8 |
    
    \barNumberCheck 25
    r16 c, d e  f g a b  c8 r |
    r16 b a g  fs e d c  b8 r |
    \clef bass r16 b r gs r b r g r g r e |
    r16 e r cs r e r c r c r a |
    r16 a r fs r a r c r e r g |
    r16 f r d r f r a r \clef treble c r e |
    r16 a b cs  d e fs g  a8 r |
    r16 d, c b  a g fs e  d8 r |
  }
}

rightHand = {
  \global
  <<
    \new Voice \rightHandUpper
    \new Voice \rightHandLower
  >>
}

leftHandUpper = \relative {
  \repeat volta 2 {
    s2. * 8 |
    
    \barNumberCheck 9
    s2. * 8 |
  }
  \repeat volta 2 {
    \barNumberCheck 17
    \voiceThree r16 d[ d] s s2 |
    r16 g[ g] s s2 |
    r16 a'[ a] s s2 |
    r16 c'[ c] s s2 |
    s2. * 4 |
    
    \barNumberCheck 25
    s4 r16 d,, c b  a g fs e |
    d8 r  r16 c d e  fs g a b |
    c8 c c c a a |
    fs8 fs fs fs d d |
    b8 b b d f a |
    c8 c c \clef treble e g b |
    d16 r r8 \clef bass r16 e, d c!  b a g fs |
    g16 b, c d  e fs g a  b8 r |
  }
}

leftHandLower = \relative {
  \repeat volta 2 {
    g'8 b'16 a  g fs e d  cs b a g |
    fs8 a'16 g  fs e d cs  b a g fs |
    e8 g'16 fs e d cs b  a g fs e |
    d8 r16 \clef bass c!32 b  a g fs e d8 r r16 c! |
    b8 r \clef treble b'16 c d e  fs g a b |
    c16 d e8  c,16 d e fs  g a b c |
    d16 e fs8  d,16 e fs g  a b c a |
    b32 g a b c d e fs  g16 r r8  r16 fs,32 e d c b a |
    
    \barNumberCheck 9
    g8 r16 a  b8\mordent r16 c  d8\mordent r16 e |
    fs8\mordent r16 g  a8\mordent r16 b  cs8\mordent r16 d |
    e8\mordent r16 fs  g8\mordent r16 a  b8\mordent r16 d, |
    cs8 r16 e  g,8 r16 b  a8\prall  r16 g |
    fs8 r16 a,  a'16 g fs e d c! b a |
    \clef bass g16 b d c  b a g fs  e d cs b |
    a16 e' g fs  e d cs b  a g fs e |
    d4~ d16 e32 fs g a b cs  d8 r |
  }
  \repeat volta 2 {
    \barNumberCheck 17
    \voiceTwo r16 d,[ d] \oneVoice r  r32 e' fs g a16 r  r32 a b c d16 r |
    \voiceTwo r16 g,,[ g] \oneVoice r  r32 \clef treble d'' e fs g16 r16
      r32 fs g a b16 r |
    \voiceTwo r16 e,[ e] \oneVoice r  r32 b' c d e16 r  r32 e fs g a16 r |
    \voiceTwo r16 a[ a] \oneVoice r  r32 b a g fs16 r  r32 g fs e ds16 r |
    r16 e d! c  b a g fs  e d c b |
    a8 r  r16 gs a b  c cs ds e |
    fs8 \clef bass r16 a,  g8 c! a[ b] |
    e,8 \clef treble r32 a' g fs  g r r16 r32 \clef bass c, b a  b r r16 r32 f
      e d |
      
    \barNumberCheck 25
    c8 r \voiceTwo r16 b' a g  fs! e d c |
    b8 r  r16 a b c  d e fs g | 
    a8 a a a fs fs |
    d8 d d d b b |
    g8 g g b d f |
    e8 e e \clef treble g b d |
    fs16 r r8 \clef bass r16 g, fs e  d c b a |
    g8 a16 b  c d e fs  g8 r | \fermataUnderBarline
  }
}

leftHand = {
  \global
  \clef bass
  \bassToTreble
  <<
    \new Voice \leftHandUpper
    \new Voice \leftHandLower
  >>
}

forceBreaks = {
  % page 1
  s2. * 2 \break
  s2. * 3 \break
  s2. * 3 \break
  s2. * 2 \break
  s2. * 3 \break
  s2. * 3 \pageBreak
  
  % page 2
  s2. * 2 \break
  s2. * 2 \break
  s2. * 3 \break
  s2. * 3 \break
  s2. * 3 \break
}

varTwentyThreeNotes =
\score {
  \header {
    piece = \markup \large \bold "VARIATIO 23 a 2 Clav."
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

varTwentyThreeMidi =
\book {
  \bookOutputName "variation-23-bwv-988"
  \score {
    \keepWithTag midi
    \articulate <<
      \new Staff = "upper" << \rightHand >>
      \new Staff = "lower" << \leftHand >>
    >>
    \midi {
      \tempo 4 = 88
    }
  }
}
