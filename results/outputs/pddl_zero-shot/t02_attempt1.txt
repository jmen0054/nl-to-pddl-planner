; ERROR: The PDDL could not be parsed: Expected 'define', found ':'  (at char 1), (line:1, col:2)
(:problem stack-blocks
  (:domain blocksworld)
  (:objects
    A - block
    B - block
    C - block)
  (:init
    (ontable A)
    (ontable B)
    (ontable C)
    (handempty))
  (:goal
    (and
      (on A B)
      (on B C)
      (ontable A)
      (ontable B)
      (ontable C)
      (handempty)))
)
