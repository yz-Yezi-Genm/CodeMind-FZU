/** Presentation only: keep API answers and citation excerpts untouched. */
export function displayAnswer(answer: string): string {
  return answer.replace(/^## [^\r\n]+ \| 来源单元[0-9]+[\t ]*(?:\r?\n|$)/gm, '');
}
