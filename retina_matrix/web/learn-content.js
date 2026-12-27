/* English consultation edition 1.0. Fixed examples only. No personal inputs. */
const retinaGuides = {
  eye: {
    iris: [
      "Iris",
      "The colored ring at the front of the eye adjusts the size of the pupil to control how much light enters.",
    ],
    retina: [
      "Retina",
      "This thin layer at the back of the eye turns light into signals. Retinitis pigmentosa affects light-sensitive cells here, called rods and cones.",
    ],
    nerve: [
      "Optic nerve",
      "This bundle of nerve fibers carries signals from the retina to the brain, where they help form the images we see.",
    ],
  },
  guides: {
    vision: {
      name: "Everyday vision",
      time: 2,
      title: "Why can I read clearly but struggle at night?",
      answer:
        "Reading letters and finding your way in dim light use different parts of vision. In many forms of retinitis pigmentosa (RP), night and side vision change while central detail is still sharp.",
      case: "Sam can read a bus number under a bright light. At dusk, Sam misses a step to the side. How can both be true?",
      takeaway:
        "An eye chart alone cannot tell us how easily someone gets around at night. The pattern and pace of change vary from person to person.",
      ask: "Which test measures the difficulty I notice in dim light?",
      check: [
        "Someone can read a clock but misses a cyclist approaching from one side. Which measurement helps map where they see?",
        ["Letter size on a chart", "Visual field", "Retinal thickness"],
        1,
        "A visual field test maps where someone detects lights at different locations. Reading letters measures central detail. A scan shows structure.",
      ],
      evidence:
        "A questionnaire study of 127 people with RP found walking at night was the most demanding of 35 mobility situations. It measured perceived difficulty. An individual’s mobility also depends on lighting, contrast and familiarity.",
      refs: [
        ["37108642", "How rods and cones are affected in RP"],
        ["10102283", "Perceived difficulty with independent mobility"],
        [
          "37466759",
          "Experiences of people with inherited retinal conditions and caregivers",
        ],
      ],
    },
    genetics: {
      name: "Genetic testing",
      time: 3,
      title: "What can a genetic test tell me?",
      answer:
        "A result can help explain why someone has RP. A gene is a set of instructions. A variant is a difference in those instructions. Many differences are harmless.",
      case: "A report mentions a variant of uncertain significance. Does finding a change mean the cause has been found?",
      takeaway:
        "An uncertain result cannot confirm the cause on its own. Even a confirmed genetic explanation cannot predict exactly how fast one person’s vision will change.",
      ask: "How certain is this result, and does it fit the pattern of inheritance in my family?",
      check: [
        "A report lists a variant of uncertain significance. What can the family conclude from this finding alone?",
        [
          "It confirms the cause",
          "Its role is still unclear",
          "It rules out inherited disease",
        ],
        1,
        "Uncertain means the evidence is insufficient. A genetics team can assess the variant, inheritance pattern and eye findings together.",
      ],
      evidence:
        "A molecular diagnosis depends on the classification of each variant, the inheritance pattern, which gene copies carry the variants and the clinical findings. An uncertain variant alone should not guide clinical decisions.",
      refs: [
        [
          "25741868",
          "ACMG and AMP standards for interpreting genetic variants",
        ],
        ["29597005", "Genetic diversity and inheritance in RP"],
        ["35796432", "Experiences of genetic testing in 12 people with RP"],
        ["42346599", "Genetic testing in inherited retinal disease"],
      ],
    },
    treatment: {
      name: "Treatment evidence",
      time: 4,
      title: "How do we know if a treatment works?",
      answer:
        "“Vision improved” can mean several things. Look for who took part, what changed compared with a control group and how long the study lasted.",
      case: "A headline says a treatment improved vision. Does that mean people read smaller letters, navigated in dimmer light or lost vision more slowly?",
      takeaway:
        "A study can show better performance on one task without showing a cure, slower degeneration or a benefit for everyone with RP.",
      ask: "Who was studied, and does the main outcome measure something that matters in everyday life?",
      check: [
        "A study finds that a group navigated a course in dimmer light after a year. What does that finding support?",
        [
          "Degeneration stopped",
          "Everyone with RP benefits",
          "Better performance on that course",
        ],
        2,
        "An improvement in mobility under study conditions is a functional outcome. Showing slower progression requires comparing rates of change over time.",
      ],
      evidence:
        "A primary outcome is the main question set in advance. A secondary outcome can be informative even when the primary outcome is inconclusive. The studies below tested different treatments in different populations. Their numbers cannot rank the treatments.",
      refs: [
        ["28712537", "RPE65 · Voretigene neparvovec phase 3 trial"],
        ["NCT00999609", "RPE65 · Registered study design"],
        ["38423215", "RPGR · XIRIUS randomized study, part 2"],
        ["NCT03116113", "RPGR · Registered outcomes for XIRIUS"],
      ],
    },
  },
  tasks: [
    [
      "Fine detail",
      "Reading the bus number",
      "Cones are packed near the center of the retina. They help us see fine detail in good light.",
      "Visual acuity",
      "Which is the smallest line of letters someone can read?",
      "It tells us little about what someone notices off to the side.",
    ],
    [
      "Side vision",
      "Noticing a step beside you",
      "The wider retina helps us notice things away from where we are looking. RP can leave gaps in this field even as central detail stays sharp.",
      "Visual field",
      "Where can someone detect a spot of light while looking straight ahead?",
      "A map of sensitivity does not directly measure walking ability.",
    ],
    [
      "Dim light",
      "Finding the way at dusk",
      "Rods help us see in low light. In many forms of RP, rods lose function first. Adapting after moving from a bright place to a darker one may become harder.",
      "Dark adaptation",
      "How does sensitivity to light change after the lights dim?",
      "This test alone cannot predict how a person will move through an unfamiliar street.",
    ],
  ],
  results: [
    [
      "Uncertain",
      "A variant of uncertain significance (VUS)",
      "There is too little evidence to tell if this difference causes disease. It may be reclassified as evidence changes.",
      "Does any new evidence clarify what this variant means?",
    ],
    [
      "Positive",
      "A genetic explanation fits",
      "When disease-causing changes match the expected inheritance pattern and eye findings, they can explain the condition. Timing and severity still vary.",
      "What evidence connects these findings to this form of RP?",
    ],
    [
      "Incomplete",
      "A change found in only one copy",
      "If a condition requires changes in both gene copies and only one copy has a known disease-causing change, the cause remains unconfirmed.",
      "Were both copies assessed, and what kinds of changes could the test miss?",
    ],
    [
      "Negative",
      "No explanation found by this test",
      "A test can miss a change or leave a gene unexamined. A negative result does not rule out inherited disease.",
      "Which genes and types of variants did this test cover?",
    ],
  ],
  genes: {
    RHO: [
      "Rhodopsin",
      "Rods use this light sensor to begin converting light into a signal. Some variants affect how it folds or moves through the cell.",
      "Usually autosomal dominant. Some forms are recessive.",
      "20374723",
      "1303237",
    ],
    USH2A: [
      "Usherin",
      "This protein helps maintain structures near a small bridge inside light-sensitive cells. Changes can be associated with retinal disease alone or with hearing loss.",
      "Autosomal recessive.",
      "33121974",
    ],
    RPGR: [
      "Retinitis pigmentosa GTPase regulator",
      "This protein helps move proteins through a bridge called the connecting cilium. Symptoms can vary widely.",
      "X-linked. People with two X chromosomes can also develop symptoms.",
      "21174525",
      "40004550",
    ],
    RPE65: [
      "A visual cycle enzyme",
      "A layer of cells behind the retina uses this enzyme to recycle a molecule needed to detect light. Finding the gene name alone cannot establish treatment eligibility.",
      "Usually autosomal recessive. Rare dominant forms exist.",
      "33261050",
    ],
  },
  studies: [
    {
      label: "RPE65",
      title: "Navigating in dimmer light",
      drug: "Voretigene neparvovec",
      id: "E01",
      brief:
        "In people with changes in both copies of RPE65 and enough viable retina, the treated group improved more on a mobility course under different lighting levels than controls after one year. Eye-related side effects occurred.",
      population:
        "People with disease-causing changes in both copies of RPE65 and enough viable retina. The trial randomized 31 participants.",
      outcome:
        "People navigated an obstacle course using both eyes. Researchers compared the change in the dimmest lighting level at which participants could complete the course.",
      result:
        "After one year, the treated group improved more on the mobility course than controls.",
      details:
        "Mean change was 1.8 light levels with treatment and 0.2 with control. The difference was 1.6 levels (95% confidence interval 0.72 to 2.41).",
      limit:
        "The trial was open-label with masked graders. Eye-related adverse events occurred. This task does not establish that degeneration stopped or that other genetic forms would benefit.",
    },
    {
      label: "RPGR",
      title: "Detecting small points of light",
      drug: "Cotoretigene toliparvovec · XIRIUS, part 2",
      id: "E04",
      brief:
        "In males with RPGR-related X-linked RP, researchers looked for a gain of at least 7 dB at five or more of 16 points after a year. Neither dose showed a significant difference in response rates versus control. Average sensitivity improved at the lower dose on a secondary measure. Serious eye events occurred in both dose groups.",
      population:
        "Males aged 10 and older with X-linked RP associated with RPGR. The trial randomized 29 participants to two dose groups or an untreated control.",
      outcome:
        "Microperimetry measures light sensitivity at individual points. The main efficacy question was what proportion of study eyes gained at least 7 decibels (dB) at 5 or more of 16 central points at 12 months compared with baseline.",
      result:
        "The main efficacy outcome was not met. Neither dose group showed a statistically significant difference from control in the proportion meeting that threshold. Average sensitivity improved at the lower dose versus control on a secondary measure.",
      details:
        "Of the 29 randomized participants, 25 had results for this outcome. Response in the study eye was 3/8 (37.5%) at the lower dose, 2/8 (25.0%) at the higher dose and 2/9 (22.2%) in controls.",
      limit:
        "Enrollment ended early, limiting statistical power. Serious eye-related adverse events occurred in both treatment groups. The secondary result cannot replace the primary outcome.",
    },
  ],
};

retinaGuides.transcript = {
  home: "Retinitis pigmentosa, often called RP, is a group of inherited conditions that affect the light-sensitive tissue at the back of the eye. Explore three questions with Retina Lab. Why can reading be easy when walking at night is hard? What can a genetic test explain? And how can we tell what a treatment actually changed?",
  vision:
    "Reading a sign and finding your way at dusk use different parts of vision. Cones near the center of the retina help us see fine detail in good light. Rods help us see in dim light. In many forms of RP, rods lose function first. Someone can still read small letters while missing a step off to the side. An eye chart alone cannot tell us how easily someone gets around at night. The pattern varies from person to person.",
  genetics:
    "A gene is a set of instructions. A variant is a difference in those instructions. Some differences cause disease, and many do not. A variant of uncertain significance means we do not yet have enough evidence to decide. A negative test can leave a genetic cause unexplained. Even a confirmed genetic cause cannot tell us exactly how quickly one person's vision will change. One question to bring to a visit is, what does this result explain, and what remains uncertain?",
  treatment:
    "When you hear that vision improved, ask three questions. Who was studied? What did the researchers measure? And how long did they follow people? In one study of people with changes in both copies of the RPE65 gene, researchers tested how well people navigated a course under different lighting. The treated group improved more on this task after one year. That finding does not tell us that degeneration stopped, or that the same benefit applies to everyone with RP.",
};
