import * as React from 'react'
import { Slot } from '@radix-ui/react-slot'
import { cva, type VariantProps } from 'class-variance-authority'
import { twMerge } from 'tailwind-merge'

const buttonVariants = cva(
  'inline-flex items-center justify-center rounded-md font-medium focus-visible:ring-2 disabled:pointer-events-none disabled:opacity-50',
  { variants: { variant: { default: 'bg-navy-900 text-white', outline: 'border bg-white text-navy-900' } },
    defaultVariants: { variant: 'default' } }
)

interface ButtonProps extends React.ButtonHTMLAttributes<HTMLButtonElement>, VariantProps<typeof buttonVariants> {
  asChild?: boolean
}

export const Button = React.forwardRef<HTMLButtonElement, ButtonProps>(
  ({ className, variant, asChild = false, ...props }, ref) => {
    const Component = asChild ? Slot : 'button'
    return <Component ref={ref} className={twMerge(buttonVariants({ variant }), className)} {...props} />
  }
)
Button.displayName = 'Button'
