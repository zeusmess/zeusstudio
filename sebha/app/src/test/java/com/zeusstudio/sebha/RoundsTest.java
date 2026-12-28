package com.zeusstudio.sebha;

import static org.junit.Assert.*;
import org.junit.Test;

public class RoundsTest {
    @Test public void lastBeadStaysLitUntilTheNextTap() {
        assertEquals(0, Rounds.shown(0, 33));
        assertEquals(33, Rounds.shown(33, 33));
        assertEquals(33, Rounds.beads(33, 33));
        assertEquals(1, Rounds.shown(34, 33));
        assertEquals(1, Rounds.round(33, 33));
        assertEquals(2, Rounds.round(34, 33));
    }

    @Test public void hundredFillsAllBeadsOnlyAtTheEnd() {
        assertEquals(32, Rounds.beads(99, 100));
        assertEquals(33, Rounds.beads(100, 100));
        assertTrue(Rounds.completes(200, 100));
        assertFalse(Rounds.completes(0, 100));
    }

    @Test public void openCountNeverStartsAgain() {
        assertEquals(150, Rounds.shown(150, 0));
        assertEquals(1, Rounds.round(150, 0));
        assertEquals(18, Rounds.beads(150, 0));
    }
}
