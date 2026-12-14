(define (problem build-tower)
  (:domain blocksworld)
  (:objects
    A - block
    B - block
    C - block)
  (:init
    (ontable A)
    (ontable B)
    (ontable C)
    (clear A)
    (clear B)
    (clear C)
    (handempty)
    (on C A)
    (on A B))
  (:goal
    (and (on A B)
         (on B C))))