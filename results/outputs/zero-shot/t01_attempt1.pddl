; ERROR: The PDDL could not be parsed: 'object'
(define (problem blocksworld-problem)
  (:domain blocksworld)
  (:objects A B)
  (:init (ontable A) (ontable B) (clear A) (clear B) (handempty))
  (:goal (and (on B A) (clear B) (handempty)))
)
