; ERROR: The PDDL could not be parsed: Expected 'define', found ':'  (at char 1), (line:1, col:2)
(:problem blocksworld-problem
  (:domain blocksworld)
  (:objects
    A - block
    B - block
    C - block
    D - block)
  (:init
    (ontable A)
    (ontable B)
    (ontable C)
    (ontable D)
    (clear A)
    (clear B)
    (clear C)
    (clear D)
    (handempty)
    (on D C)
    (on C B)
    (on B A))
  (:goal
    (and
      (ontable A)
      (ontable B)
      (ontable C)
      (ontable D)))
)
