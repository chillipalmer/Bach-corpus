%...+....1....+....2....+....3....+....4....+....5....+....6....+....7....+....

\version "2.24.0"
\language "english"

\include "global-variables.ily"

global = {
  \time 4/4
  \key g \minor
}

rightHand = \relative {
  \global
  \repeat volta 2 {
    r2 r16 \stemUp a' bf c  d c bf a |
    g8 d' g, c~  c16 fs, g a  \voiceOne bf a g fs |
    g8 r r g  af g af a |
    bf16 c d c  bf a g fs  ef'8 r r c~ |
    c16 c bf a  bf c d e  f!8 e  f16 g a8~ |
    \oneVoice a16 g f a  g f e d  cs8.\downprall b16 \voiceOne cs d e8 |
    d8 r r d  ef! d ef e |
    f8 g a g~  g fs16 e  d cs d8 |
  }
  \repeat volta 2 {
    \barNumberCheck 9
    r2 r16 af' g f!  e f g e |
    c8 d16 ef!  f8 bf,  r16 f' ef d  c ef d f |
    ef8 f g4~  g16 f g af  d, c d f |
    bf,16 c d bf  ef8 af,~  af8 g16 f  g8 ef'~ |
    ef8 d16 c  d8 r  r16 e, f! g  f e d c |
    c'16 bf c8  fs, r  r d'16 c  bf a g f |
    ef8 r r c'~  c bf!  a bf16 c |
    d8 f,!  ef[ c']~  c16 bf32 a! g a fs16  g4 | \fermataOverBarline
  }
}

leftHandUpper = \relative {
  \repeat volta 2 {
    \voiceThree r16 bf c d  ef d c bf  a8 ef' a, d~ |
    d16 g, a bf  c bf a g  a8 r r \voiceUp a |
    bf8 a bf b  c16 d ef d  c \voiceDown bf! a g |
    \voiceUp fs'8 r r d~  d16 \voiceDown d c bf  c \voiceUp d e fs |
    g8 fs  g16 a bf8~  bf16 a g bf  a g f \voiceDown e |
    d8.\prall cs16  d e f8  e r r \voiceUp e |
    f8 e f fs  g a bf a~ |
    a8 g16 f  e d e8  d4 r |
  }
  \repeat volta 2 {
    \barNumberCheck 9
    r16 bf' a g  fs g a fs  d8 e16 f  g8 c, |
    r16 g' f ef!  d f ef g  f8 g af4~ |
    af16 g af bf  \voiceDown ef, d ef g  c, d ef c  f8 bf,~ |
    bf8 af16 g  af8 \voiceUp f'~  f ef16 d  ef8 r |
    \voiceDown r16 fs, g a!  g fs e d  \voiceUp d' c d8  \voiceDown g,8 r |
    \voiceUp r8 ef'!16 d  c bf a g  fs8 r r d'~ |
    d8 c  b c16 d  ef8 \voiceDown g, fs[ \voiceUp d'] |
    d16 c32 bf a bf \voiceDown g16  af16 g8 fs16  g4 r |
  }
}

leftHandLower = \relative {
  \repeat volta 2 {
    \voiceTwo g,4 g' fs f |
    e4 ef  d16 a bf c  d8 d, |
    g16 d' e fs  g f ef d  c8 b c cs |
    \oneVoice d8 bf c d  \voiceTwo g4~  g16 fs g a |
    bf16 c d8  g, g'  d4. c8 |
    bf8 a bf g  a16 e f g  a b cs! a |
    \oneVoice d16 f, g a  d, c' bf a  g bf, c d  g, g'8 cs,16 |
    d16 a' d8~  d8. cs16  d16 bf a g  fs a fs d |
  }
  \repeat volta 2 {
    \barNumberCheck 9
    d8 d'4 c8  b8 bf4 a!16 g |
    a8 af4 g8  d ef f bf, |
    ef8 r r ef  \voiceTwo af4. g16 f |
    g4~ g16 f ef d  ef g, af bf  ef, g a b |
    c4 r8 c  bf!4 r8 bf |
    \oneVoice a16 g a bf  a g fs e  d c' d ef!  d c bf a |
    g16 f' g af  g f ef d  \voiceTwo c b c cs  d ef d c |
    bf!16 a bf b  c8 d  g,16 d' bf d  g d bf g | \fermataUnderBarline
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
  s1 * 2 \break
  s1 * 3 \break
  s1 * 3 \break
  s1 * 3 \break
  s1 * 3 \break
}

varTwentyOneNotes =
\score {
  \header {
    piece = \markup \large \bold \column {
      "VARIATIO 21"
      "Canone alla Settima"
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

varTwentyOneMidi =
\book {
  \bookOutputName "variation-21-bwv-988"
  \score {
    \keepWithTag midi
    \articulate <<
      \new Staff = "upper" << \rightHand >>
      \new Staff = "lower" << \leftHand >>
    >>
    \midi {
      \tempo 4 = 32
    }
  }
}
