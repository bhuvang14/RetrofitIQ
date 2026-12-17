import { Component, type ReactNode } from 'react'

export const NO_3D = 'The 3D view could not be shown here. The map and tables show the same results.'

/** Keeps a failure in the 3D view from taking the rest of the page with it. */
export default class Safe3D extends Component<{ children: ReactNode }, { failed: boolean }> {
  state = { failed: false }

  static getDerivedStateFromError() {
    return { failed: true }
  }

  render() {
    return this.state.failed ? <p className="notice" role="status">{NO_3D}</p> : this.props.children
  }
}
