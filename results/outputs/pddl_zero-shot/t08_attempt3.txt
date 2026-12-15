; ERROR: The PDDL could not be parsed: 'object'
(define (problem blocksworld-problem)
  (:domain blocksworld)
  (:objects
    A B C D E
  )
  (:init
    (ontable A)
    (ontable B)
    (ontable C)
    (ontable D)
    (ontable E)
    (clear A)
    (clear B)
    (clear C)
    (clear D)
    (clear E)
    (handempty)
    (on E C)
    (on D E)
  )
  (:goal
    (and (on A B)
         (on C E))
  )
)
