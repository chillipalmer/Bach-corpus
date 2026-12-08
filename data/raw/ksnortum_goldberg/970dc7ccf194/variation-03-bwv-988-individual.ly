\version "2.24.0"

\include "includes/header-paper.ily"
\include "includes/variation-03-bwv-988-parts.ily"

\header {
  opus = \markup \column {
    \halign #RIGHT "Johann Sebastian Bach"
    \halign #RIGHT "BWV 988"
  }
}

\paper {
  print-all-headers = ##f
  ragged-last-bottom = ##t
  max-systems-per-page = 5
  min-systems-per-page = 0
}

\varThreeNotes
\varThreeMidi