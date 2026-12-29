import java.util.ArrayList;
import java.util.Arrays;

public class SolverTest {
    static Participant person(int places, int... ranks) {
        Participant p = new Participant("fixture", places, ranks.length);
        for (int i = 0; i < ranks.length; i++) p.setRanking(i, ranks[i]);
        return p;
    }

    static void check(boolean condition) {
        if (!condition) throw new AssertionError();
    }

    public static void main(String[] args) {
        Participant a = person(1, 1, 2), b = person(1, 2, 1);
        Participant x = person(1, 1, 2), y = person(1, 2, 1);
        SMPSolver s = new SMPSolver(new ArrayList<>(Arrays.asList(a, b)),
                                    new ArrayList<>(Arrays.asList(x, y)), true);
        a.setMatch(1); y.setMatch(0);
        b.setMatch(0); x.setMatch(1);
        check(!s.isStable());
        s.printStats(); // must print No
        check(s.match() && s.isStable());
        y.setRanking(0, 1); y.setRanking(1, 2);
        check(s.isStable()); // y prefers a, but a prefers x
        check(s.getAvgReceiverRegret() == 0.5);
        check(s.getAvgReceiverRegret() == 0.5 && s.getAvgTotalRegret() == 0.25);

        Participant school = person(2, 1, 2);
        SMPSolver seats = new SMPSolver(new ArrayList<>(Arrays.asList(school)),
            new ArrayList<>(Arrays.asList(person(1, 1), person(1, 1))), true);
        for (int run = 0; run < 2; run++) {
            check(seats.match() && seats.isStable());
            check(school.matchExists(0) && school.matchExists(1));
        }
    }
}
