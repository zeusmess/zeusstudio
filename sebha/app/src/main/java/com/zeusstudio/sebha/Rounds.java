package com.zeusstudio.sebha;

/** The arithmetic of a count in rounds. A target of 0 means that a round never ends. */
final class Rounds {
    static final int BEADS = 33;

    private Rounds() {}

    /** The number on the display: 1 to target, and 0 only before the first tap. */
    static int shown(int count, int target) {
        return count == 0 || target == 0 ? count : (count - 1) % target + 1;
    }

    /** The round that the shown number belongs to, from 1. */
    static int round(int count, int target) {
        return count == 0 || target == 0 ? 1 : (count - 1) / target + 1;
    }

    static boolean completes(int count, int target) {
        int size = target == 0 ? BEADS : target;
        return count > 0 && count % size == 0;
    }

    /** How many of the 33 beads are lit. */
    static int beads(int count, int target) {
        if (target == 0) return shown(count, BEADS);
        return shown(count, target) * BEADS / target;
    }
}
