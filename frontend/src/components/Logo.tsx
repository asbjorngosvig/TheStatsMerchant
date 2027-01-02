import type { SVGProps } from "react"

/** Three rising bars form the hat. Keep the seams transparent on every background. */
export function Logo(props: SVGProps<SVGSVGElement>) {
  return (
    <svg aria-hidden="true" viewBox="0 0 100 100" {...props}>
      <g transform="rotate(-12 50 50)" fill="var(--accent)">
        <path d="M22 37V24Q22 19 27 19H33Q38 19 38 24V37ZM42 37V16Q42 11 47 11H53Q58 11 58 16V37ZM62 37V8Q62 3 67 3H73Q78 3 78 8V37Z" />
        <rect x="5" y="41" width="90" height="9" rx="4.5" />
        <path fill="var(--ink)" d="M10 55H27.5Q28 70 17.5 78A40 40 0 0 1 10 55ZM32.5 55H47.5V94.92A40 40 0 0 1 20.7 82.25Q33 72 32.5 55ZM52.5 55H67.5Q67 72 79.3 82.25A40 40 0 0 1 52.5 94.92ZM72.5 55H90A40 40 0 0 1 82.5 78Q72 70 72.5 55Z" />
      </g>
    </svg>
  )
}
