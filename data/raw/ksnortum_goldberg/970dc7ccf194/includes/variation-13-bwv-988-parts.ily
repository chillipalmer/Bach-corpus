%...+....1....+....2....+....3....+....4....+....5....+....6....+....7....+....

\version "2.24.0"
\language "english"

\include "global-variables.ily"

%%% Positions and shapes %%%

moveClefA = \once \override Staff.Clef.extra-spacing-width = #'(-1 . 0)

%%% Music %%%

global = {
  \time 3/4
  \key g \major
}

rightHand = \relative {
  \global
  \repeat volta 2 {
    b'32 c b a b8~  b32 fs g a b16 c \appoggiatura { d32 } c16 b a g |
    d'32 e d cs d8~  d32 cs d e fs16 g \appoggiatura { a32 } g16 fs e d |
    g32 a g fs g8~  g32 fs e fs g16 e  a, b' a g |
    \appoggiatura { g32 } fs e fs e d8~  d32 cs d e fs16 g  a b32 c! b16 a |
    g32 f e16 f8~\mordent  f32 d g a b c d16  c b a g |
    f32 e d16 \appoggiatura { d16 } e8~  e32 d c b c d e16  d g e c |
    b32 a g16 a8~  a32 g a b c fs, g a  d, fs e d a' g fs c' |
    c32 b a16 b8~  b32 a g fs g b d fs  g fs e d fs a b c |
    
    \barNumberCheck 9
    b32[ a g16]~  g32[ fs e16]~  e32[ ds e16]~  e32[ fs g16]~  g32[ a b16]~
      b32 g fs e |
    a32[ g fs16]~  fs32[ e d16]~  d32[ cs d16]~  d32[ e fs16]~  fs32[ g a16]~
      a32 fs e d |
    g32( a b a) g16-. fs-.  e32( fs g fs) e16-. d-.  cs32( d e d) cs16-. b-. |
    a4.~\prall a32 cs b a  b cs d e fs16 g\turn |
    a32-. d,( cs d e d cs d)  a d g, d' fs, d' e, d'  fs, d' a d fs, d' d,
      c'! |
    b32-. d( cs d e d cs d)  b d a d g, d' fs, d'  g, d' b d g, d' e, d' |
    cs32-. g( fs g a g fs g)  e'-. cs( b cs d cs b cs)  g'-. e( d e a g fs e) |
    fs16( cs) cs( d)
      << 
        { \voiceOne d( g,) g( fs)  fs4 } 
        \new Voice { \voiceFour r8 cs d4 } 
      >> |
  }
  \repeat volta 2 {
    \barNumberCheck 17
    \tag layout { \grace { s1024 } } \oneVoice fs'32 g fs e fs8~  fs32 e fs g
      a16 b  \appoggiatura { c!32 } b16 a g fs |
    g32 a g fs g8~  g32 fs, g a b16 c  \appoggiatura { d32 } c16 b a g |
    e'32 fs e ds e8~  e16 gs gs a  a b b c |
    e,32 ds cs16 ds8~\mordent  ds~ ds32 ds e fs  e ds cs b a g a fs' |
    g,32-. e'( ds e f e ds e)  fs e g e a e b' e,  c' e, d' e, c' e, b' e, |
    c'32-. e,( ds e f e ds e)  c' e, b' e, a e g e  fs e g e a e ds! cs |
    ds32-. a'( g a b a g a)  b,-. g'( fs g a g fs g)  a,-. fs'( e fs g a g
      fs) |
    g16( ds) ds( e)  
      << 
        { \voiceOne e( a,) a( g)  g8~\mordent g32 b c d } 
        \new Voice { \voiceFour r8 ds,\noBeam e r } 
      >> |
      
    \barNumberCheck 25
    \oneVoice e'32 f e ds e8~  e16 a, \appoggiatura { b32 } a16 g
      \appoggiatura { a32 } g16 fs! fs e' |
    d32 e d cs d8~  d16 g, \appoggiatura { a32 } g16 f  \appoggiatura { g32 }
      f16 e e d' |
    c32 b a16~ a32 g fs16~  fs32 e d16~ d32 e fs16~  fs32 g a16~ a32 b c16~ |
    c32 d c b c g' fs e  fs b a g a d c b  c b a g fs e d c |
    b32-. g'( fs g a g fs g)  c,-. fs( e fs g fs e fs)  d-. f( e f g f e d) |
    e32-. c( b c d c b c)  d-. b( a b c b a b)  cs-. bf( a bf c bf a g) |
    fs32-. c'( b! c d c b c)  fs-. c( b c d c b c)  a'-. c,( b c d c b a) |
    b16( fs) fs( g)  g( c,) c( b)  b4 | \fermataOverBarline
  }
}

leftHandUpper = \relative {
  \repeat volta 2 {
    \voiceThree r8 r16 b d2~ |
    d8. a16 d2~ |
    d8. b16 cs2 |
    r8 r16 fs, a2 |
    r8 r16 d, g2~ |
    g8. fs!16 g2~ |
    g8. e16 fs2 |
    r8 r16 d g4 r |
    
    \barNumberCheck 9
    r8 b e2~ |
    e8 a, d2~ |
    d8 b g2~ |
    g16 a g fs  g8 r r4 |
    r8 a d4. a8 |
    g8 b e4. b8 |
    a8 cs g'[ e] cs4 |
    d8 e, fs[ bf] a4 |
  }
  \repeat volta 2 {
    \barNumberCheck 17
    % Hack to get the advisory treble clef to the right of the repeat sign.
    % Can't use articulate.ly because of this.
    \tag layout { \grace { s1024 } } \clef treble r8 r16 fs' a2 |
    r8 r16 d, g2~ |
    g8. gs16  a8 d, e g~ |
    g8 fs16 e fs8 \clef bass r r4 |
    r8 b,4 a gs8 |
    r8 c4 e8 c a |
    r8 fs\noBeam g e'4 ds8 |
    e8 fs, g[ c] b r |
    
    \barNumberCheck 25
    r8 r16 g  c d e8  d cs |
    b8. fs16  b c! d8  c b |
    a8 e a[ c] a fs |
    d4 r r |
    r8 e' ef d g[ b,] |
    c8 g a[ d] e a,~ |
    a8 a16 g  a4 g8 fs |
    g8 a << { b fs g4 } \new Voice { \voiceFour d8\rest ef d4 } >> |
  }
}

leftHandLower = \relative {
  \repeat volta 2 {
    \voiceTwo g4. g8 fs e |
    fs4. b8 a b |
    e,4. a8 g a |
    d,4. e8 d c! |
    b4. g8 a b |
    c4. a8 b c |
    d4. d8 c d |
    g,4. g8 b d |
    
    \barNumberCheck 9
    g4. g8 fs e |
    fs4. b8 a b |
    e,4. fs8 e d |
    cs4. e8 a, g |
    fs8 fs'16. e32  fs8 a d,[ fs] |
    g, g'16. fs32  g8 b e,[ g] |
    a,8 a'16. g32  a4. a8 |
    d,2. |
  }
  \repeat volta 2 {
    \barNumberCheck 17
    % Hack to get the advisory treble clef to the right of the repeat sign.
    % Can't use articulate.ly because of this.
    \tag layout { \grace { s1024 } } \moveClefA \clef treble d'4. c!16[ b c8
      a] |
    b4. d8 g, b |
    c4. b8 c a |
    b4. \clef bass b,8 cs ds |
    e,8 g'16 a  g8 fs e4 |
    a,8 a'16 g!  a8 c a fs |
    b,8 ds e[ g] b4 |
    e,2~ e8 d! |
    
    \barNumberCheck 25
    c4 r8 c' b as |
    b8 b, r b' a gs |
    a8 a, r4 r |
    r8 a d, fs a[ d] |
    g,8 g' a b r8 g |
    c,8 e f[ fs]  g fs16 e |
    d4. fs8 e d |
    g,4 e\rest g | \fermataUnderBarline
  }
}

leftHand = {
  \global
  \clef bass
  \mergeDifferentlyDottedOn
  <<
    \new Voice \leftHandUpper
    \new Voice \leftHandLower
  >>
}

forceBreaks = {
  % page 1
  s2.\noBreak s2.\noBreak s2.\break
  \grace { s32 } s2.\noBreak s2.\noBreak s2.\break
  s2.\noBreak s2.\noBreak s2.\break
  s2.\noBreak s2.\noBreak s2.\break
  s2.\noBreak s2.\break
  s2.\noBreak s2.\noBreak s2.\pageBreak
    
  % page 2
  s2.\noBreak s2.\noBreak s2.\break
  s2.\noBreak s2.\break
  s2.\noBreak s2.\break
  s2.\noBreak s2.\noBreak s2.\break
  s2.\noBreak s2.\break
}

varThirteenNotes =
\score {
  \header {
    piece = \markup \large \bold "VARIATIO 13 a 2 Clav."
  }
  \keepWithTag layout  
  \new PianoStaff <<
    \new Staff = "upper" \rightHand
    \new Staff = "lower" \leftHand
    \new Devnull \forceBreaks
  >>
  \layout {}
}

% Can't use articulate.ly because of the spacer grace problem before a repeat
% \include "articulate.ly"

varThirteenMidi =
\book {
  \bookOutputName "variation-13-bwv-988"
  \score {
    \keepWithTag midi
    % \articulate <<
    \unfoldRepeats <<
      \new Staff = "upper" << \rightHand >>
      \new Staff = "lower" << \leftHand >>
    >>
    \midi {
      \tempo 4 = 48
    }
  }
}
