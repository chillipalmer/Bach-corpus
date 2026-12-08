%...+....1....+....2....+....3....+....4....+....5....+....6....+....7....+....

\version "2.24.0"
\language "english"

\include "global-variables.ily"

%%% Positions and shapes %%%

tieShapeA = \shape #'((0 . 0) (0 . -3) (0 . -2) (0 . 0)) \etc

%%% Music %%%

global = {
  \time 2/4
  \key g \minor
}

rightHandUpper = \relative {
  \tempo "Andante"
  \repeat volta 2 {
    s2 |
    \voiceOne r16 d''16 d e  e fs fs g |
    \oneVoice g4~  g16 a bf c |
    d16 a a32 gs a16  d,4~ |
    \voiceOne d8 ef16( f)  ef( d) d( c) |
    bf8 r r \oneVoice c |
    g'32 a fs16 g a  bf c d c |
    bf16 \grace { a8 } g16 d8~ \voiceOne d ef |
    
    \barNumberCheck 9
    d8 r  r16 ef d c |
    bf16( c) c( d)  d ef! ef d |
    d8 r r a' |
    bf8 d,16 e~  e16 f8 g16 |
    \oneVoice a8 bf, c! a' |
    r8 f32 a g16~ \voiceOne g16 g8 g16~ |
    \oneVoice g16 f32 g a16 bf  a f cs8 |
    r8 g'~  g16 fs32 e fs8 |
  }
  \repeat volta 2 {
    \barNumberCheck 17
    s2 |
    \voiceOne r8 ef[ d c] |
    g'16 g,8 af16~  af16 bf8 c16 |
    bf8 f' g d |
    ef16 d c8  r16 bf8 c16 |
    d16 bf f d  ef f g af |
    bf2~ |
    bf16 c32 d ef d c16  d ef32 f ef f g16 |
    
    \barNumberCheck 25
    f8 r r4 |
    r16 c( c d)  ef e g, e' |
    \oneVoice fs4~  fs16 g a bf |
    c16 bf a g \voiceOne fs16 g fs8~ |
    fs16 a g8  r c, |
    g8. a16  bf16 c d e |
    \oneVoice fs16 g a fs  g fs e32 d c'16~ |
    c16 fs, g a  bf c d8 | \fermataOverBarline
  }
}

rightHandLower = \relative {
  \repeat volta 2 {
    r16 g' g( f)  f( ef) ef( d) |
    \voiceFour d4~  d16 \voiceDown c bf a |
    g16 cs cs32 d cs16  g'4~ |
    g8 fs16 e  fs16( a) \voiceUp g( a) |
    bf8 r r a |
    d,32 c ef16 d c  bf \voiceDown a g a |
    bf16 d g8~  g fs\prallprall |
    g8 r \voiceUp r16 fs g a |
    
    \barNumberCheck 9
    bf16( a) a( g)  g( fs) fs( g) |
    g8 r r \voiceDown c, |
    bf8 \voiceUp g'16 f~  f16 \voiceDown e8 d16 |
    cs8 \voiceUp bf' a \voiceDown cs, |
    r8 d32 cs d16~  d16 d8 d16~ |
    d16 e32 d cs16 b  cs e \voiceUp a8 |
    \voiceDown r8 d,~  d16 e32 f e d e16 |
    d4 r |
  }
  \repeat volta 2 {
    \barNumberCheck 17
    \voiceUp b'8\rest fs[ g a] |
    d,16 d'8 c16~  c16 bf8 a16 |
    bf8 ef, d g |
    f16 g af8  r16 bf8 af16 |
    g16 bf ef g  f ef d c |
    bf2-\tieShapeA ~ |
    bf16 af32 g f g af16  g f32 ef f ef d16 |
    ef8 r r4 |
    
    \barNumberCheck 25
    r16 af( af g)  fs f d' f, |
    ef4~  ef16 \voiceDown d c bf |
    a16 bf c d  ef d ef8~ |
    ef16 c d8 \voiceUp r a' |
    d8. c16  bf a g f |
    ef16 d c ef  d e fs32 g \voiceDown a,16~ |
    a16 ef'! d c  bf a g fs |
    g4 r |
  }
}

rightHand = {
  \global
  <<
    \new Voice \rightHandUpper
    \new Voice \rightHandLower
  >>
}

leftHand = \relative {
  \global
  \clef bass
  \repeat volta 2 {
    g8 g, r g'~ |
    g16 fs32 e fs8  r d |
    ef!8 e r ef'! |
    d16 cs d8  r16 c bf a |
    g32( fs g16) c, g'  c( fs,) fs( g) |
    g16 fs g a  d,8 ef |
    \voiceTwo bf8 bf'16 c  d8 d |
    g,8 bf,32 c d bf \oneVoice g8 r |
    
    \barNumberCheck 9
    r16 fs' g a  bf8 a |
    g16 fs8 e16  \voiceTwo fs32 a g8 fs16 |
    g16 a bf a  g32 a g16  f32 g f16 |
    e16 f g e  cs d e cs |
    f32 e d16  g4 fs8 |
    bf8 e, a cs, |
    d8 f16 e  f8 a |
    d16 c!32 bf a g a16  d,4 |
  }
  \repeat volta 2 {
    \barNumberCheck 17
    \oneVoice d16( ef'!) ef( d)  d( c) c( bf) |
    bf16( fs) fs( g)  g( d) d8~ |
    d16 c32 bf c16 f,  f' bf, ef8~ |
    ef16 d32 c d c bf16  ef g, af bf |
    c,16 g' c bf  af g af8~ |
    af16 af' bf af  g f ef f |
    g16 af bf8  bf,8. af'16 |
    g16( f) f( ef)  f( g) g( af) |
    
    \barNumberCheck 25
    c,8 b  r16 a! b g |
    c8 c' r \voiceTwo c,~ |
    c16 d' ef bf  a bf c g |
    g8( fs16) g  \oneVoice a bf32 c d ef c16 |
    bf32 d c16 bf32 c a16  g32 a f16 ef32 f d16 |
    c16 ef32 d ef16 fs,  g8 \voiceTwo r16 c |
    d8 r16 ef  c8 d |
    g16 d32 c bf c a16  g4 | \fermataUnderBarline
  }
}

forceBreaks = {
  % page 1
  s2 * 3 \break
  s2 * 3 \break
  s2 * 3 \break
  s2 * 4 \break
  s2 * 3 \pageBreak
  
  % page 2
  s2 * 4 \break
  s2 * 3 \break
  s2 * 3 \break
  s2 * 3 \break
}

varFifteenNotes =
\score {
  \header {
    piece = \markup \large \bold \column {
      "VARIATIO 15 a 1 Clav."
      "Canone alla Quinta"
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

varFifteenMidi =
\book {
  \bookOutputName "variation-15-bwv-988"
  \score {
    \keepWithTag midi
    \articulate <<
      \new Staff = "upper" << \rightHand >>
      \new Staff = "lower" << \leftHand >>
    >>
    \midi {
      \tempo 8 = 58
    }
  }
}
