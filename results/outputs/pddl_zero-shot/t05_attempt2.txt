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
    (ontable C)
    (clear A)
    (clear C)
    (handempty)
    (on B A)
    (on D C))
  (:goal
    (on A C)))
