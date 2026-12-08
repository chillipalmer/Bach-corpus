%...+....1....+....2....+....3....+....4....+....5....+....6....+....7....+....

\version "2.24.0"
\language "english"

\include "global-variables.ily"
\include "force-initial-clef.ily"

%%% Positions and shapes %%%

beamPositionsA = \once \override Beam.positions = #'(-4 . -5)

%%% Music %%%

global = {
  \time 3/4
  \key g \major
}

rightHand = \relative {
  \global
  \trebleToBass
  \repeat volta 2 {
    g,8\mordent r \clef treble \upprallTrill g'''4.~\startTrillSpan
      g16\stopTrillSpan fs32 g |
    a8 r \clef bass fs,,4~\mordent fs16 a g fs |
    e8 r \clef treble e''( d  cs d16 e) |
    fs,8 r \clef bass \noTrill c,4.~\startTrillSpan c16\stopTrillSpan b32 c |
    b8 g b d  g[ b,] |
    c8 e g c  e,[ g] |
    fs8[ a]  d, fs a c |
    b8[ g b d] g r |
    
    \barNumberCheck 9
    \clef treble r16 b'32 a b16-. r r e,32 d e16-. r r a,32 g a16-. r |
    r16 a'32 g a16-. r r d,32 cs d16-. r r g,32 fs g16-. r |
    r16 g'32 fs g16-. r r b,32 a b16-. r r e,32 d e16-. r |
    \clef bass  r16 g,32 fs g16-. r r cs,32 b cs16-. r r g32 fs g16-. r |
    \clef treble r32 d'' e fs a fs e d  r d e fs a fs e d  r d e fs a fs e d |
    b'8-. r \clef bass f,-. r e-. r |
    \clef treble r16 e'32 d e16-. a32 g  a16-. d,32 cs d16-. g32 fs  g16-.
      cs,32 b cs16-. fs32 e |
    fs16-. d cs d  fs32 e d16 a'32 g fs16  d'8 r |
  }
  \repeat volta 2 {
    \barNumberCheck 17
    fs16 a d a  fs a d, fs  a fs g a | 
    d,16 g b g  d g b, d  g b, c d |
    g,16 c e c  a c fs, a  c fs, g a |
    ds,16 fs b fs  ds fs b, ds  fs ds e fs |
    b,16 e g e  b e g, b  e ds e g |
    c,16 f a f  c f a, c  f e f a |
    ds,16 fs! a fs  ef fs b, ef  \clef bass fs, a g fs |
    g16 b e b  g b e, fs  g e g b |
    
    \barNumberCheck 25
    e8 r16 e,32[ d! e16]-. r r c'32[ b c16]-. r r \clef treble a'32 g! |
    a16-. r r \clef bass d,,32[ c d16]-. r r b'32[ a b16]-. r r \clef treble
      g'32 fs |
    g16-. r r \clef bass c,,32[ b c16]-. r r a'32[ g a16]-. r r \clef treble 
      fs'32 e |
    fs16-. r r d'32[ c d16]-. r r g32[ fs g16]-. r r b32 a |
    b8-. r d,,-. r f-. r |
    r32 e f g c g f e  r fs g a c a g fs  r g a bf cs bf a g |
    d'16 c!32 b! c16-. b32 a  b16-. bf32 a bf16-. a32 g  a16-. d32 c d16-. g,32
      fs |
    g32 a b! c d c b a  g16 b d, g  g,8 r | \fermataOverBarline
  }
}

leftHand = \relative {
  \global
  \clef bass
  \repeat volta 2 {
    b16 g d g  b g d' b  g b a g |
    d'16 a fs a  \beamPositionsA d a \clef treble a' fs  d fs e d |
    g16 d b d  g e b' g  e b' a g |
    d'16 a fs a  d a a' fs  d fs e d |
    g16 d b d  g d b' g  d f e d |
    e16 c g c  e c g' e  c d c b |
    a16 fs d fs  a fs d' a  fs a g fs |
    g16 d b d  g d b' g  d' c b a |
    
    \barNumberCheck 9
    g8 r16 g'32[ fs g16]-. r r cs,32[ b cs16]-. r r fs,32 e |
    fs16-. r r fs'32[ e fs16]-. r r b,32[ a b16]-. r r e,32 d |
    e16-. r r e'32[ d e16]-. r r g,32[ fs g16]-. r r cs,32 b |
    cs16 r r \clef bass e,32[ d e16]-. r r a,32[ g a16]-. r r fs32 e |
    fs8-. r \clef treble d'''-. r c-. r |
    \clef bass r32 g, a b d b a g  r g a bf d bf a g  r gs a b d b a gs |
    a16 cs32 b cs16-. fs,32 e  fs16-. b32 a b16-. e,32 d  e16-. a32 g a16-.
      d,32 cs |
    d32 e fs g a g fs e  d16 fs a, d  d,8 r |
  }
  \repeat volta 2 {
    \barNumberCheck 17
    d'8 r \clef treble \upprallTrill c'''!4.~\startTrillSpan c16\stopTrillSpan
      b32 c |
    b8 r f,4~\mordent f16 a g f |
    e8 r fs'!( a  ds, e16 fs) |
    b,8 r \clef bass \downprallTrill a,,4.~\startTrillSpan a16\stopTrillSpan
      g32 a |
    g8 e g b g e |
    a8 a, a' c b a |
    b8 ds fs b  b,[ \clef treble e'16 ds] |
    e8 g  b[ e16 ds e8] r |
    
    \barNumberCheck 25
    \clef bass r16 c,,32 b c16-. r r a'32 gs a16-. r r e'32 d e16-. r |
    r16 b,32 a b16-. r r g'32 fs g16-. r r d'32 c d16-. r |
    r16 a,32 g a16-. r r e'32 d e16-. r r c'32 b c16-. r |
    \clef treble r16 a'32 g a16-. r r fs'32 e fs16-. r r a32 g a16-. r |
    r32 g, a b d b a g  r g a b d b a g  r g a b d b a g |
    c8-. r \clef bass a,-. r e-. r |
    fs16-. a32 g a16-. d32 c  d16-. g,32 fs g16-. c32 b!  c16-. fs,32 e fs16-.
      b32 a |
    b16-. g fs g  b32 a g16 d'32 c b16  g'8 r | \fermataUnderBarline
  }
}

forceBreaks = {
  % page 1
  \repeat unfold 2 { s2.\noBreak } s2.\break\noPageBreak
  \repeat unfold 3 { s2.\noBreak } s2.\break\noPageBreak
  \repeat unfold 2 { s2.\noBreak } s2.\break\noPageBreak
  \repeat unfold 1 { s2.\noBreak } s2.\break\noPageBreak
  \repeat unfold 1 { s2.\noBreak } s2.\break\noPageBreak
  \repeat unfold 1 { s2.\noBreak } s2.\pageBreak
  
  % page 2
  \repeat unfold 3 { s2.\noBreak } s2.\break\noPageBreak
  \repeat unfold 2 { s2.\noBreak } s2.\break\noPageBreak
  \repeat unfold 2 { s2.\noBreak } s2.\break\noPageBreak
  \repeat unfold 1 { s2.\noBreak } s2.\break\noPageBreak
  \repeat unfold 1 { s2.\noBreak } s2.\break\noPageBreak
}

varFourteenNotes =
\score {
  \header {
    piece = \markup \large \bold "VARIATIO 14 a 2 Clav."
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

varFourteenMidi =
\book {
  \bookOutputName "variation-14-bwv-988"
  \score {
    \keepWithTag midi
    \articulate <<
      \new Staff = "upper" << \rightHand >>
      \new Staff = "lower" << \leftHand >>
    >>
    \midi {
      \tempo 4 = 90
    }
  }
}
