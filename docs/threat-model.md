# Threat Model: What Generated UI Can Do Wrong

A generated UI spec is untrusted input produced by a model. This document
records the failure modes the rule set defends against, grouped by who gets
hurt. It is a checklist for reviewers, not a guarantee of safety.

## The user gets hurt

- **Destructive or payment actions without confirmation** (ACTION004,
  ACTION008). A generated "Delete account" or "Pay now" that fires on first
  tap turns a model mistake into data or money loss.
- **Unreadable or unusable screens** (A11Y001–A11Y009). Missing labels,
  low contrast, tiny touch targets and broken focus order lock out users
  who rely on assistive technology — and quietly fail everyone else too.
- **Sensitive data on screen** (BIND005, SEC003). Binding `user.password`
  or an API token into a label, or collecting a password in an unmasked
  field, exposes secrets to shoulder-surfers, screenshots and logs.

## The product gets hurt

- **Script and markup injection** (ACTION001, ACTION002, BIND002, BIND003,
  SEC001). `javascript:` URLs, raw HTML in text, script-like binding
  expressions and inline event handlers are the classic paths from
  generated content to code execution in the renderer.
- **Unapproved destinations** (ACTION003, SEC002, SEC004). Links, WebViews
  and images pointing at domains nobody reviewed enable phishing,
  tracking pixels and content the product never agreed to show. Plain
  `http` links (ACTION007) downgrade transport security on the way.
- **Unknown components and actions** (STRUCT002, ACTION006). Anything off
  the allowlist is behavior nobody tested. The allowlist is the contract;
  extending it should be a deliberate, reviewed act.
- **Resource exhaustion** (LAYOUT001–LAYOUT003). Extremely deep or wide
  trees can stall layout, blow the render budget, or crash low-end devices.
  Budgets turn that into a validation failure instead.

## The brand gets hurt

- **Off-system design** (TOKEN001–TOKEN005). One-off colors, spacing and
  type sizes make generated screens look subtly wrong and erode trust in
  the product's design language.
- **Placeholder and shouting copy** (CONTENT001–CONTENT003), and
  **unlocalizable strings** (I18N001–I18N004), ship a screen that reads as
  unfinished in every market.

## Out of scope

The tester does not judge whether the generated screen is the *right*
screen for the task, whether copy is truthful, or whether a flow is
deceptive in ways that need product context (dark patterns). Those need
human review and product-level testing; the contract gate keeps the
mechanical, checkable failures from ever reaching that review.
