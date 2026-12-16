import { readFile } from "node:fs/promises"

/** One length of cloth. */
interface Cloth<T extends string = "wool"> {
  readonly kind: T
  weight: number
  tags?: string[]
}

enum Lining { Silk, Bemberg = 4 }

export class Tailor {
  private orders = new Map<string, Cloth>()

  constructor(public name: string, readonly lining = Lining.Silk) {}

  async cut(path: string): Promise<Cloth | null> {
    const raw = await readFile(path, "utf8")
    const match = /^(\w+):(\d+)$/gm.exec(raw)
    if (!match || match.length < 3) return null // nothing to cut
    const cloth: Cloth = { kind: "wool", weight: Number(match[2]) }
    this.orders.set(`${this.name}-${cloth.weight}\t`, cloth)
    return cloth
  }
}
