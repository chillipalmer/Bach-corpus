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
    r8 g'16 fs  g8 a16 b  c b a g |
    d'16 a b cs  d e fs g  a8 r |
    r8 g16 fs  e d cs b  a g fs g |
    g8( fs16)\prall e  \voiceOne d8 b'\rest b4\rest |
    r16 d8.~  d16 b a g  f e d f |
    e16 g c d  e8 a,4 a8~ |
    a16 b fs g  \oneVoice a g fs e'  d c b a |
    g4 b\rest b\rest |
    
    \barNumberCheck 9
    r16 fs g a  b cs d fs  e d cs b |
    a16 g fs e  d8 r r4 |
    \voiceOne r8 cs'~  cs16 b a b  cs d e fs |
    \oneVoice g8 g,16 fs  \voiceOne g4~  g16 b a g |
    fs16 e fs g  fs a g fs  e4~ |
    e8 d' cs b a[ fs'] |
    g,4. fs8  e16 a g8~ |
    g8 fs16 e  fs16 d'8 cs16  d8 r |
  }
  \repeat volta 2 {
    \barNumberCheck 17
    \oneVoice R2. |
    r8 g,16 fs  g8 a16 b  c b a g |
    g'4~ g16 fs! a g  fs g e8 |
    \grace { e16 } fs8~ fs32 es fs g  fs8 a, r fs' |
    g16 fs g a  g fs e d  c b a g |
    \voiceOne fs2.~ |
    fs8 fs16 g  fs8 fs  fs g16 a |
    g4 r e~ |
    
    \barNumberCheck 25
    \oneVoice e16 fs g e  fs g gs a  b c d e |
    \voiceOne d8 r r4 r |
    r16 c, d e  d ef fs! g  fs g a b |
    a2.~ |
    a8 d, e fs  g16 b a c |
    \oneVoice b8[ a b c]  d8.\mordent e16 |
    d4~ d16 b c d  e fs g a |
    b16 g d b  g8 r r4 | \fermataOverBarline
  }
}

leftHandUpper = \relative {
  \repeat volta 2 {
    s2. |
    \voiceThree r8 d'16 e  d8 c!16 b  a b c d |
    g,16 c b a  g fs e d  e4 |
    r8 d16 e  fs g \voiceUp a b  c! d e d |
    d8( e16) fs  g8 r r4 |
    \voiceDown r16 g,8.~  g16 b c \voiceUp d  e fs g e |
    fs16 d \voiceDown a g  fs8 c'4 c8~ |
    c16 b \voiceUp e d  c d e \voiceDown fs,  g a b c |
    
    \barNumberCheck 9
    d4 r r |
    \voiceUp r16 e d cs  b \voiceDown a g e  fs g a b |
    \voiceUp cs16 d e fs  g8 r r4 |
    \voiceDown r8 a,~  a16 \voiceUp b cs b  a \voiceDown g fs e |
    d8 \voiceUp d'16 e  d4~  d16 b cs d |
    e16 fs e d  e cs d e  fs4~ |
    fs8 g, a b cs[ \voiceDown e,] |
    \voiceUp d'4. e8  fs16 cs d8 |
  }
  \repeat volta 2 {
    \barNumberCheck 17
    \voiceDown r8 d16 e  d8 c!16 b  a b c d |
    d,4~ d16 e c d  e d f8 |
    \grace { f16 } e8~ e32 f! e ds  e8 c' r e, |
    ds16 e ds cs  ds e fs g  a b cs ds |
    e2.~ |
    e8 \voiceUp e16 ds  e8 e  e ds16 cs |
    ds4 r fs4~ |
    fs16 e ds fs  e d cs c  b \voiceDown a g fs |
    
    \barNumberCheck 25
    g8 r r4 r |
    \voiceUp r16 a' gs fs  gs f e d  e d c b |
    c2.~ |
    c8 g' fs[ e]  d16 b c a |
    b8 c b \voiceDown a  g8.\prallprall fs16 |
    g4~  g16 b a g  fs e d c |
    b16 d g b  d8 g,~  g16 a fs8 |
    g4 r r |
  }
}

leftHandLower = \relative {
  \repeat volta 2 {
    \voiceTwo g4 g g |
    fs4 fs fs |
    e4 e cs8 r |
    d16 d, d'8  r c!16[ b  a8 c] |
    \oneVoice b4 b b |
    \voiceTwo c4 c c |
    d4 d d |
    g8. b,16  e d c e  d c b a |
    
    \barNumberCheck 9
    b8 g r  g'16[ fs g8 e] |
    fs8 b r b,16 cs  d8 b |
    \oneVoice e16 fs g fs  e8 fs e d |
    \voiceTwo cs16 d e d  cs8 e cs[ a] |
    d4 r16 d e fs  g a g fs |
    \oneVoice g8 g,  r16 e' fs g  a fs e d |
    b'16 b, e d  cs a d g  a e cs a |
    d16 e d cs  d8[ a] d, r |
  }
  \repeat volta 2 {
    \barNumberCheck 17
    \voiceTwo d'4 d c! |
    b8[ c b a]  g a16 b |
    c8 b c[ e] a, c |
    b4 r r |
    r8 e fs g a b |
    \oneVoice c16 d c b  c b a g  a fs g a |
    b16 c b a  b fs ds fs  b, ds cs b |
    e16 c! b a  g b e ds  \voiceTwo e8 d |
    
    \barNumberCheck 25
    c8 c'  r16 e, d c  d c b a |
    \oneVoice b8 b' r16 d, c b  c b a gs |
    a8 a'  r16 b a g  a g fs e! |
    fs16 e d cs  d c b a  b a g fs |
    g16 a' g fs  \voiceTwo g fs e ds  e4~ |
    e16 d c e  d4. a8 |
    b8 r r e c[ d] |
    g,4~ g16 b d fs  g4 | \fermataUnderBarline
  }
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
  % page 1
  s2. * 3 \break
  s2. * 3 \break
  s2. * 3 \break
  s2. * 3 \break
  s2. * 4 \pageBreak
  
  % page 2
  s2. * 3 \break
  \grace { s16 } s2. * 3 \break
  s2. * 3 \break
  s2. * 3 \break
}

varTwelveNotes =
\score {
  \header {
    piece = \markup \large \bold \column {
      "VARIATIO 12"
      "Canone alla Quarta"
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

varTwelveMidi =
\book {
  \bookOutputName "variation-12-bwv-988"
  \score {
    \keepWithTag midi
    \articulate <<
      \new Staff = "upper" << \rightHand >>
      \new Staff = "lower" << \leftHand >>
    >>
    \midi {
      \tempo 4 = 92
    }
  }
}
