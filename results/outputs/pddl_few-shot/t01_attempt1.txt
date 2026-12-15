; CHECK OK
(define (problem example-def)
  (:domain blocksworld)
  (:objects A B - block)
  (:init
    (on A B)
    (ontable B)
    (clear A)
    (handempty))
  (:goal
    (and (on B A))))
