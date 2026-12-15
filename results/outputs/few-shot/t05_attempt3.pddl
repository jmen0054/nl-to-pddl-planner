; ERROR: Block a is in more than one place at once: b, the table.
; ERROR: Block b is not anywhere (not on the table, a block, or in the hand).
; ERROR: Block c is in more than one place at once: d, the table.
; ERROR: Block d is not anywhere (not on the table, a block, or in the hand).
; ERROR: Block b is marked clear, but a is on top of it.
; ERROR: Block d is marked clear, but c is on top of it.
(define (problem example-def)
  (:domain blocksworld)
  (:objects A B C D - block)
  (:init
    (on A B)
    (on C D)
    (ontable A)
    (ontable C)
    (clear B)
    (clear D)
    (handempty))
  (:goal
    (and (on A C))))
