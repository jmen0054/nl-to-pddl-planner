; ERROR: Block b is in more than one place at once: a, the table.
; ERROR: Block c is in more than one place at once: b, the table.
; ERROR: Block d is in more than one place at once: c, the table.
; ERROR: Block a is marked clear, but b is on top of it.
; ERROR: Block b is marked clear, but c is on top of it.
; ERROR: Block c is marked clear, but d is on top of it.
(define (problem example-def)
  (:domain blocksworld)
  (:objects A B C D - block)
  (:init
    (on D C)
    (on C B)
    (on B A)
    (ontable A)
    (ontable B)
    (ontable C)
    (ontable D)
    (clear A)
    (clear B)
    (clear C)
    (clear D)
    (handempty))
  (:goal
    (and (ontable A)
         (ontable B)
         (ontable C)
         (ontable D))))
