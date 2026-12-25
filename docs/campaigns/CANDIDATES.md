# Mathematical candidates in isolated area

**F1 · Synthetic test.** The agent seeks approximations for the response measured in the virtual scenario. The proposal describes the trajectory of the simulation, with the premises and noise already present in it. No result of this validates a biological mechanism or an intervention in people. The review occurs separately.

## Estimated object

Each setting uses one line of search and one mechanism at a time. In A, the observation is trafficking, in B is ATP and in C is the glial marker. Observation always corresponds to the scenario group. The contract of [propose](../../retina_campaigns/candidates.py) only accepts intensity, instant, mean observed and mechanism identifier. The adjustment does not receive hidden states. In A, the target of exploratory path adjustment differs from the protocol's primary signaling question.

Synthetic intensity x ranges from 0 to 0.5 in A and C or from 0 to 1 in B. The discrete time is τ = 0, 1, 2, 3 or 4. We keep only moments present at all intensities. Repeated measures of the same coordination provide a single mean. The absence of three distinct intensities or a common post-basal instant interrupts the adjustment. The field `blocked` distinguishes abstaining without model from a tie between evaluable models.

## Grammar and choice

Grammar only produces equations of form **b(τ) + a · f(x) · g(τ/4)**. The text of the formula is a rounded description. The calculation uses the coefficients stored with full precision in `dsl`. The measurements are dimensionless, the expressions are also.

1. The agent starts with f and g identity. Replace one branch with z2 or 2z/(1+z). It also allows 4z(1−z) in the temporal branch. There are five alternatives to the root. Intercepts for instant and common inclination are estimated by least squares after focusing the data within each instant.
2. Only the maximum observed intensity is reserved entirely for scoring, including all times. None of your answers follow for the adjustment. Within the training, the agent omits an entire intensity at a time, re-makes the coefficients and measures the average absolute error. Internal loss adds 0.001 per extra transformation. Selects the mutation of the smallest loss, with tie in the fixed order of grammar. With only two training intensities, it fixes the saturation of x beforehand. The List `trace` Keeps the losses and refusals.
3. The process refuses inclination without identifiable variation of the centered predictor (sum of squares below 10−12) and any prediction outside of [0, 1], with rounding tolerance of 10⁻¹². The monotonicity of f allows to verify both extremes for each τ. Sensitivity reports the difference in response between maximum and zero per instant.
4. The simple reference is the mean of training for the moment. The mutation also faces the linear root if available. Compare the average absolute errors of the coordinates reserved. Overcoming the best reference by more than the margin produces exploratory result. Losing by more than the margin refutes the gain in this test. The other cases are inconclusive. The computational margin is equivalent to a resolution of the synthetic reader (0.001 a.u.) plus another by additional transformation. It's a rule of preference for simplicity without inferential interpretation. Waste follows the increasing order of intensity and time.
5. The procedure is deterministic. The seed follows the original simulation. Identity includes line, mechanism, mathematical representation and hash of training observations. A new seed with identical data does not make the equation unpublished. To repeat the comparison, [predict](../../retina_campaigns/candidates.py) verifies grammar and identity, applies the frozen coefficients and accepts only moments already covered.

**Limits.** The test is internal and retrospective. The design policy should ignore the maximum level reserved when planning new points. The forecast may reuse the same random flow between conditions. The reserve does not constitute an independent blind test or clinical sample. The search tests only six low-dimensional structures. The answers are not extrapolated to continuous times. The models describe signals and do not change the integrator, mass balances or frozen protocols.

## Isolation and reproduction

The [executable](../../retina_campaigns/isolated.py) requires Linux with libseccommp.so.2. Each adjustment and each prediction initiate another Python interpreter in isolated mode, without inherited environment, with private descriptors closed. After loading the trusted modules and before reading the request, it activates resource limits, prevents acquisition of privileges and applies a minimum list of system calls. Checks on startup itself if file opening and socket creation receive refusal. Only the input, output and discard of process errors remain connected. There is no code evaluation sent by the user.

The limit of each process is 128 MiB address space, two seconds CPU, four real seconds, no file writing and up to 128 KiB JSON input. If the isolation fails, the proposal is blocked. A forecast requested directly fails explicitly. No calculations are repeated without the filter. Identity check detects accidental changes. The authorization to incorporate must be verified by the registration of reviews.

To check grammar, separation by intensity, disposal of private fields, stability, abstentions and isolation failures, run at the root:

~~~sh
python -m unittest discover -s tests/campaigns -p test_candidates.py -v
~~~
