%...+....1....+....2....+....3....+....4....+....5....+....6....+....7....+....

\version "2.24.0"
\language "english"

\include "global-variables.ily"

%%% Positions and shapes %%%

slurShapeA = \shape #'((-1.5 . 0) (-1.5 . 0.5) (0 . 0.5) (0 . 0)) Slur

%%% Music %%%

global = {
  \time 3/4
  \key g \minor
}

rightHand = \relative {
  \global
  \tempo "Adagio"
  \repeat volta 2 {
    r16 d'' \grace { ef } d32 cs d16  \appoggiatura { \slurUp d } bf'8~ bf32 a
      g f  ef16 d8 cs!16~ |
    cs16 c \grace { d } c32 b c16  \appoggiatura { \slurUp \slurShapeA c }
      af'8~ af32 g f ef  df16 c8 b!16~ |
    b16 bf \grace { c } bf32 a bf16  fs' g8 cs,16~  cs d8 g,16 |
    g16 a32 bf a8 r4 r |
    r16 d, \grace { ef } d32 cs d16  \appoggiatura { \slurUp d } d'8~ d32 c! bf
      a  g f af16~ af32 d, f16~ |
    f16 ef \grace { f } ef32 d ef16  \appoggiatura { \slurUp ef } ef'8~ ef32 d
      c bf!  a! g bf16~ bf32 e, g16~ |
    g16 fs \grace { g } fs32 e fs16  \tuplet 3/2 8 { 
      b16 c ef!  cs[ d fs,]  bf a d,  ef[ b c!]~
    } |
    c16 bf!32 a bf8 r4 r |
    
    \barNumberCheck 9
    r32 d e fs g bf g16~  g bf8 b16  c cs8 d16 |
    ds16 e~ e32 bf' a g  fs e d8 d16  d' cs8 c16 |
    b16 bf~ bf32 a gs16~  gs a~ a32 d, c bf  c a bf g! f e f d' |
    f,32\prallprall e f16 e8  r32 d cs d e f g a  bf a d16~ d32 cs e16~ |
    e16 a, \grace { bf } a32 gs a16  \appoggiatura { \slurUp a } a'8~ a32 bf(
      a gs)  a-. d,( c bf) c-. c( bf a) |
    a16 bf \grace { c } bf32 a bf16  \appoggiatura { \slurUp bf } bf'8~ bf32
      ef,! d cs  d c'! b8 d,16 |
    cs16 bf!8 a16  ef'!16 d~ d32 cs e g  bf16 a~ a64 g f! e d32 cs |
    \alternative {
      { cs8( d) r4 r | }
      { 
        \barNumberCheck 17 
        cs8( d) r4 r | 
      }
    }
  }
  \repeat volta 2 {
    r16 a' \grace { bf } a32 gs a16  ef! d~ d32 e fs g  a c, ef8 d16~ |
    d16 f \grace { g } f32 ef f16  af, g~ g32 a b c  d f, af8 g16~ |
    g16 c8 b16  c32 ef df8 c16~  c32 f ef!16~ ef32 f ef d |
    ef32 a!( bf16 ef, d) r4 r |
    \stemDown
    r16 bf \grace { cf } bf32 af bf16  bf bf'~ bf32 cf bf af  bf16 df,~ df32 cf
      bf16~ |
    \stemNeutral
    bf16 cf \grace { df } cf32 bf cf16  cf cf'~ cf32 ff, ef d  ef df' c8
      ef,16 |
    d!16 cf8 bf16  ff' ef~ ef32 d f af  cf16 bf~ bf64 af gf f ef32 d |
    
    \barNumberCheck 25
    d8( ef) r4 r |
    r16 g, \grace { af } g32 fs g16  \appoggiatura { \slurUp g } ef'8~ ef32 d
      c bf  af!16 g8 fs16~ |
    fs16 f \grace { g } f32 e f16  df'8~ df32 c bf af  gf16 f8 e16~ |
    e16 ef \grace { f } ef32 d ef16  c'8~ c32 bf af g  fs16 ef'~ ef32 d cs16 |
    cs16( d) ef,( d)  r32 e fs g a bf c d  ef! d g16~ g32 fs a16~ |
    a16 d, \grace { ef } d32 cs d16  d'8~ d32 c! bf a  g d' f,16~ f32 ef d c! |
    d32 af' g f ef d c b  c f ef d c bf a! g  a d c bf a g fs e |
    fs32 bf a g fs e d cs  d g fs e d c bf a  bf ef d c bf a g fs |
    
    \barNumberCheck 33
    \alternative {
      { \grace { fs8 } g4 r r | }
      { g4 r r | \bar "|." \fermataOverBarline }
    }
  }
}

leftHandUpper = \relative {
  \repeat volta 2 {
    \voiceThree bf4 r8 d c! bf |
    a4 r8 c bf! af |
    g4 r8 bf a g~ |
    g8 fs16 e  fs a8 c16~  c fs,8 a16~ |
    a16 fs g8 r g  d16 f g af |
    af8 g r a  e16 g a bf |
    bf8 a r a g fs~ |
    fs8 g16 fs  g16 d8 ef16~  ef32 d g16~ g32 fs c'16~ |
    
    \barNumberCheck 9
    c16 bf32 a bf8  r g' g g |
    g8 fs r f f f |
    f8 e r ef ef d |
    d8 cs r4 r |
    r8 d d ef! ef4 |
    r8 e e f f4 |
    r8 fs fs g g4~ |
    \alternative {
      { g8 fs16 e fs4 r | }
      { 
        \barNumberCheck 17 
        g8\repeatTie fs16 e fs4 r | 
      }
    }
  }
  \repeat volta 2 {
    \clef treble r8 f f fs fs g |
    g8 d r f f ef |
    ef8 d ef e f gf~ |
    gf8 f16 gf  af d,8 ef32 f  gf ef f8 cf16~ |
    cf16 bf ef8 ef ff ff4 |
    r8 f! f gf gf4 |
    r8 g! g af af4~ |
    
    \barNumberCheck 25
    af8 g!16 f g8. a32 b  c f, af8 g16 |
    f8 ef r g f ef |
    d4 r8 f ef df |
    c4 r8 \clef bass ef16[ d! c8 bf] |
    a!8. a16  d8 c bf a |
    d,8 fs fs g g af |
    r8 g g a! a bf! |
    r8 a a bf bf c!~ |
    
    \barNumberCheck 33
    \alternative {
      { c8 bf16 a  bf4 r | }
      { c8\repeatTie bf16 a  bf8 r r4 | }
    }
  }
}

leftHandLower = \relative {
  \repeat volta 2 {
    \voiceTwo g4 r8 g g g |
    g8 fs r f f f |
    f8 e r ef ef ef |
    d4 r8 ef d c |
    bf4 r8 bf b b |
    b8 c r c cs cs |
    cs8 d r d d d |
    g,4 r8 g bf d |
    
    \barNumberCheck 9
    g8. d'16  g8 f! ef! d | 
    cs8[ a]  d c bf a |
    g8[ c]  f, fs g gs |
    a8 bf a g f e |
    f4 r8 fs fs g |
    g4 r8 gs gs a |
    a4 r8 a cs a |
    \alternative {
      { d4. c!8 bf a | }
      { 
        \barNumberCheck 17 
        d4. a8 d,4 | 
      }
    }
  }
  \repeat volta 2 {
    \clef treble d'4 r8 c c bf |
    bf8 g16 a  bf8 b b c |
    c4 r8 g af a |
    bf4 r8 cf bf af |
    gf4 r8 g g af |
    af4 r8 a a bf |
    bf4 r8 bf d bf |
        
    \barNumberCheck 25
    ef4 r8 f ef d |
    c4 r8 c c c |
    c8 b r bf bf bf |
    bf8 a! r \clef bass af af g |
    g8 fs r fs g c, |
    bf4 r8 bf bf b |
    b16 d c8 r c c cs |
    cs16 e d8 r d d d |
    
    \barNumberCheck 33
    \alternative {
      { g4~ g8 d  g,16 a' bf c | }
      { g4~ g16 fs g d  g,4 | \fermataUnderBarline }
    }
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
  s2. * 2 \break
  s2. * 2 \break
  s2. * 4 \pageBreak
  
  % page 2
  s2. * 3 \break
  s2. * 3 \break
  s2. * 3 \break
  s2. * 3 \break
  s2. * 2 \break
}

varTwentyFiveNotes =
\score {
  \header {
    piece = \markup \large \bold "VARIATIO 25 a 2 Clav."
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

varTwentyFiveMidi =
\book {
  \bookOutputName "variation-25-bwv-988"
  \score {
    \keepWithTag midi
    \articulate <<
      \new Staff = "upper" << \rightHand >>
      \new Staff = "lower" << \leftHand >>
    >>
    \midi {
      \tempo 8 = 40
    }
  }
}
