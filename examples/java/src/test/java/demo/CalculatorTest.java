package demo;
import org.junit.jupiter.api.Test;
import static org.junit.jupiter.api.Assertions.*;
class CalculatorTest {
    @Test void adds() { assertEquals(5, Calculator.add(2, 3)); }
    @Test void rejectsOverflow() { assertThrows(ArithmeticException.class, () -> Calculator.add(Integer.MAX_VALUE, 1)); }
}
