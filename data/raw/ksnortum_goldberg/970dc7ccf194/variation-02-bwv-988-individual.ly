\version "2.24.0"

\include "includes/header-paper.ily"
\include "includes/variation-02-bwv-988-parts.ily"

\header {
  composer = "Johann Sebastian Bach"
  opus = "BWV 988"
}

\paper {
  print-all-headers = ##f
  ragged-last-bottom = ##t
  max-systems-per-page = 5
  min-systems-per-page = 0
}

\varTwoNotes
\varTwoMidi