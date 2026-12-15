; ERROR: Block c is marked clear, but d is on top of it.
; ERROR: Block d is marked clear, but e is on top of it.
(define (problem example-def)
  (:domain blocksworld)
  (:objects A B C D E - block)
  (:init
    (on E D)
    (on D C)
    (ontable C)
    (ontable A)
    (ontable B)
    (clear E)
    (clear D)
    (clear C)
    (clear A)
    (clear B)
    (handempty))
  (:goal
    (and (on A B)
         (on C E))))
