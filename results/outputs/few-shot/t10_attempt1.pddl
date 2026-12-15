; ERROR: Block d is marked clear, but a is on top of it.
(define (problem example-def)
  (:domain blocksworld)
  (:objects A B C D E - block)
  (:init
    (on B E)
    (ontable E)
    (on A D)
    (on D C)
    (ontable C)
    (clear B)
    (clear A)
    (clear D)
    (handempty))
  (:goal
    (and (on C A)
         (on A B)
         (ontable D))))
