package com.project.bootcamp.model.dto;

import org.junit.jupiter.api.Test;

import java.time.LocalDate;

import static org.junit.jupiter.api.Assertions.assertEquals;

class StockDTOTest {

    @Test
    void gettersShouldReturnValuesSetBySetters() {
        LocalDate date = LocalDate.of(2020, 12, 31);
        StockDTO dto = new StockDTO();

        dto.setId(5L);
        dto.setName("MGLU3");
        dto.setPrice(19.99);
        dto.setDate(date);
        dto.setVariation(-2.0);

        assertEquals(5L, dto.getId());
        assertEquals("MGLU3", dto.getName());
        assertEquals(19.99, dto.getPrice());
        assertEquals(date, dto.getDate());
        assertEquals(-2.0, dto.getVariation());
    }
}
