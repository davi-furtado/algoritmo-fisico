// Peças do kit fora de foco: são elas que dão cor ao vidro dos painéis.
const COMMAND =
  'M0 10Q0 0 10 0H26L36 12H52L62 0H290Q300 0 300 10V90Q300 100 290 100H62L52 112H36L26 100H10Q0 100 0 90Z'
const VALUE = 'M0 12Q0 0 12 0H168Q180 0 180 12V58Q180 70 168 70H12Q0 70 0 58Z'
const OPERATOR = 'M35 0H95A35 35 0 0 1 95 70H35A35 35 0 0 1 35 0Z'

const PIECES = [
  [COMMAND, '#1a73ff', 'translate(-60 60) rotate(-14) scale(1.9)'],
  [OPERATOR, '#a03dff', 'translate(640 -20) rotate(18) scale(2.2)'],
  [COMMAND, '#16c253', 'translate(960 210) rotate(9) scale(1.7)'],
  [VALUE, '#ff4fa3', 'translate(420 420) rotate(-8) scale(1.8)'],
  [COMMAND, '#00c2d1', 'translate(-90 640) rotate(11) scale(1.8)'],
  [VALUE, '#ff8a00', 'translate(1010 700) rotate(-16) scale(2)']
]

export function Backdrop() {
  return (
    <svg
      className="backdrop"
      viewBox="0 0 1400 900"
      preserveAspectRatio="xMidYMid slice"
      aria-hidden="true"
    >
      {PIECES.map(([path, color, transform]) => (
        <path key={color} d={path} fill={color} transform={transform} />
      ))}
    </svg>
  )
}
