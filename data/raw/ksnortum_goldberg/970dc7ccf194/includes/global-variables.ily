%...+....1....+....2....+....3....+....4....+....5....+....6....+....7....+....
\version "2.24.0"

voiceFive = #(context-spec-music (make-voice-props-set 4) 'Voice)

fermataOverBarline = {
  \override Score.TextMark.self-alignment-X = #CENTER
  \textEndMark \markup { \musicglyph "scripts.ufermata" }
}

fermataUnderBarline = {
  \tweak direction #DOWN
  \textEndMark \markup { \musicglyph "scripts.dfermata" }
}

staffDown = \change Staff = "lower" 
staffUp = \change Staff = "upper" 

voiceDown = {
  \change Staff = "lower"
  \voiceThree 
}
voiceUp = {
  \change Staff = "upper"
  \voiceFour 
}

hideNoteHead = \once {
  \omit Stem
  \omit Dots
  \omit Flag
  \hideNotes
  \override NoteColumn.ignore-collision = ##t
}

schleiferMarkup = \markup {
  \large \halign #.2 \raise #0.0
  \combine
  \halign #.8 \musicglyph "scripts.prall"
  \rotate #140 \normalsize \raise #2.4 \musicglyph "flags.u3"
}
schleiferGrace =
#(define-music-function (note) (ly:music?)
   #{
     \grace {
       \once\override NoteHead.stencil = #ly:text-interface::print
       \once\override NoteHead.X-extent = #'(-2 . -0)
       \once\override NoteHead.text = \schleiferMarkup
       \once\omit Stem
       \once\omit Flag
       $note
     }
   #})

upprallTrill = \once \override TrillSpanner.bound-details.left.text = 
  \markup \concat { 
    \raise #1.0 
    \smaller 
    \musicglyph "scripts.upprall" 
    \hspace #-0.2
  }

downprallTrill = \once \override TrillSpanner.bound-details.left.text = 
  \markup \concat { 
    \raise #1.0 
    \smaller 
    \musicglyph "scripts.downprall" 
    \hspace #-0.2
  }

noTrill = \once \override TrillSpanner.bound-details.left.text = ""

tupletOff = {
  \omit TupletBracket
  \omit TupletNumber
}
tupletOn = {
  \undo \omit TupletBracket
  \undo \omit TupletNumber
}

beamQuarterNotes.34 = {
  \set Staff.beamExceptions = #'()
  \set Staff.baseMoment = #(ly:make-moment 1/4)
  \set Staff.beatStructure = 1,1,1
}

beamEighthNotes.34 = {
  \set Staff.beamExceptions = #'()
  \set Staff.baseMoment = #(ly:make-moment 1/8)
  \set Staff.beatStructure = 1,1,1,1,1,1
}

beamEighthNotes.24 = {
  \set Staff.beamExceptions = \beamExceptions { 16[ 16 16 16] }
  \set Staff.baseMoment = #(ly:make-moment 1/8)
  \set Staff.beatStructure = 4,0
}
