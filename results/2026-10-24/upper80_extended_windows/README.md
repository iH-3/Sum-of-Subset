# October 24 finite-model receipts

The dated entries below refer to successive snapshots. The [root-by-root inventory and latest recovery guide](../../../verification/upper80/README.md) reconciles the complete closures.

End-of-day finite ledger:4653/4654 original roots closed, with only `(4,142,0)`
remaining. The four `minimizer_case*_receipt.json` files record the independent
j5_219 leaf replays. `canonical_minimizer_packet_receipt.json` verifies their
complete integer partition by reusing those identities. Global80 remains
unproved. `last_root_frontier_receipt.json` freezes the three completed new
last-root stages; later canonical-partition work is separate.

Preceding checkpoint: the complete positive root `(4,142,1)` is now closed.
`positive_canonical_gap_receipt.json` records the new W=1 exact replay;
`canonical_positive_packet_receipt.json` checks its combination with the
immutable W=2..7 slices, without another arithmetic replay. The current
finite total is4652/4654; the global upper bound is still81.

`canonical_frontier_receipt.json` identifies the35 frozen newer checkpoints.
The older frontier packets remain immutable because existing closure
certificates reference their hashes. Case0 of the j5 canonical-minimizer
partition is closed; cases1,2,3 and allthree ownerless-hit cases remain open.
Fresh source-envelope continuation uses new capacity rules and separate
output paths. Stored controls are not invitations to repeat old searches.

The remainder of this file records earlier historical checkpoints.

## Earlier incremental runs

Earlier: `gap_closure_receipt.json` certifies assembly of all 12 alternatives
of `(5,413,0)`. Only its new final alternative was freshly replayed; the
11 earlier closed records were matched to the immutable verified frontier.
`gap_packet_receipt.json` checks the unchanged assembled packet. Total:
4,651 original roots closed, three open; no global bound80 claim.

`strengthened_joint_receipt.json` verifies the newly strengthened credit51
tree for `(5,219,0)`: 1,771 nodes, 581 closed leaves, 1,071 open leaves.
The 421 previously closed leaves were preserved; only open nodes received
new discovery under 255 additional verified facts and improved credit.
`extreme_frontier_receipt.json` identifies the frozen 17-checkpoint snapshot.

The following paragraphs describe the earlier snapshots.

The new k=0, k=1 and unrestricted (5,256,0), (5,266,0), (5,268,0), (5,270,0) records each passed exact replay
before packaging. `closure_receipt.json` checks that their order-preserving
record identities match those replays. It reuses the immutable, previously
verified k=2..7 packet and its receipt. It does not rerun the old baseline or
old closed searches. The resulting five new original-root closures leave
four original roots open, and do not establish structural applicability.

`verify_extended_windows.py` can independently replay the six new records.
`--replay-prior-ranks` additionally opts into repeating the old rank replay;
that option was deliberately not used in this continuation.

The other files are new focused implementation controls and explicitly
partial partition receipts. They do not imply further original-root closure.
The first-gap core classification has new independently checked alternative
1 in addition to the previously closed alternative 3. The complete shape-capacity
partition now has an exact receipt closing cases 1,2,3 and retaining case0. In the 12-way
`(5,413,0)` partition, new alternatives 2 and 8 have exact receipts and only
alternative 3 remains open. Neither change yet closes an original root.
The completed joint trees retain all open leaves: 1,343 at depth3 for
`(5,219,0)` and 272 at depth4 for `(5,413,0)`. Those depths are not restarted.
